import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

/**
 * Main App Component
 * Handles PDF upload, text extraction display, and page navigation
 */
function App() {
  // State management
  const [selectedFile, setSelectedFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [pdfData, setPdfData] = useState(null);
  const [currentPage, setCurrentPage] = useState(0);

  // API endpoint - change this if backend is hosted elsewhere
  const API_URL = 'http://localhost:8000';

  /**
   * Handle file selection from input
   */
  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    
    // Reset states when new file is selected
    setError(null);
    setPdfData(null);
    setCurrentPage(0);
    
    // Validate file type
    if (file && file.type === 'application/pdf') {
      setSelectedFile(file);
    } else if (file) {
      setError('Please select a valid PDF file');
      setSelectedFile(null);
    }
  };

  /**
   * Upload PDF to backend and extract text
   */
  const handleUpload = async () => {
    if (!selectedFile) {
      setError('Please select a PDF file first');
      return;
    }

    // Prepare form data
    const formData = new FormData();
    formData.append('file', selectedFile);

    setLoading(true);
    setError(null);

    try {
      // Send POST request to backend
      const response = await axios.post(`${API_URL}/upload-pdf`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      // Store extracted data
      setPdfData(response.data);
      setCurrentPage(0); // Start at first page
      
    } catch (err) {
      // Handle different error scenarios
      if (err.response) {
        // Backend returned an error response
        setError(err.response.data.detail || 'Failed to process PDF');
      } else if (err.request) {
        // Request made but no response received
        setError('Cannot connect to server. Please ensure the backend is running.');
      } else {
        // Something else went wrong
        setError('An unexpected error occurred');
      }
      
      setPdfData(null);
    } finally {
      setLoading(false);
    }
  };

  /**
   * Navigate to previous page
   */
  const handlePreviousPage = () => {
    if (currentPage > 0) {
      setCurrentPage(currentPage - 1);
    }
  };

  /**
   * Navigate to next page
   */
  const handleNextPage = () => {
    if (pdfData && currentPage < pdfData.pages.length - 1) {
      setCurrentPage(currentPage + 1);
    }
  };

  /**
   * Reset application state
   */
  const handleReset = () => {
    setSelectedFile(null);
    setPdfData(null);
    setCurrentPage(0);
    setError(null);
    setLoading(false);
  };

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <h1>PDF to Visual Story</h1>
        <p>Phase 1: PDF Text Extraction</p>
      </header>

      <div className="container">
        {/* Upload Section */}
        {!pdfData && (
          <div className="upload-section">
            <h2>Upload PDF Document</h2>
            
            <div className="file-input-wrapper">
              <input
                type="file"
                accept=".pdf"
                onChange={handleFileSelect}
                disabled={loading}
                id="file-input"
              />
              <label htmlFor="file-input" className="file-input-label">
                {selectedFile ? selectedFile.name : 'Choose PDF File'}
              </label>
            </div>

            <button
              onClick={handleUpload}
              disabled={!selectedFile || loading}
              className="upload-button"
            >
              {loading ? 'Processing...' : 'Extract Text'}
            </button>

            {/* Error Display */}
            {error && (
              <div className="error-message">
                <strong>Error:</strong> {error}
              </div>
            )}

            {/* Loading Indicator */}
            {loading && (
              <div className="loading-indicator">
                <div className="spinner"></div>
                <p>Extracting text from PDF...</p>
              </div>
            )}
          </div>
        )}

        {/* Text Display Section */}
        {pdfData && !loading && (
          <div className="text-display-section">
            {/* Document Info */}
            <div className="document-info">
              <h2>{pdfData.filename}</h2>
              <p>Total Pages: {pdfData.total_pages}</p>
              <button onClick={handleReset} className="reset-button">
                Upload New PDF
              </button>
            </div>

            {/* Page Content */}
            <div className="page-content">
              <div className="page-header">
                <h3>Page {pdfData.pages[currentPage].page_number} of {pdfData.total_pages}</h3>
              </div>

              <div className="text-content">
                {pdfData.pages[currentPage].content ? (
                  <pre>{pdfData.pages[currentPage].content}</pre>
                ) : (
                  <p className="no-content">No text content on this page</p>
                )}
              </div>
            </div>

            {/* Navigation Controls */}
            <div className="navigation">
              <button
                onClick={handlePreviousPage}
                disabled={currentPage === 0}
                className="nav-button"
              >
                ← Previous
              </button>

              <span className="page-indicator">
                Page {currentPage + 1} / {pdfData.total_pages}
              </span>

              <button
                onClick={handleNextPage}
                disabled={currentPage === pdfData.total_pages - 1}
                className="nav-button"
              >
                Next →
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Footer */}
      <footer className="footer">
        <p>Phase 1: PDF Upload & Text Extraction Only</p>
      </footer>
    </div>
  );
}

export default App;