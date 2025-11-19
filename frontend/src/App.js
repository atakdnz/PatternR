import React, { useState, useRef } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [selectedImage, setSelectedImage] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [predictions, setPredictions] = useState(null);
  const [examples, setExamples] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef(null);

  const handleImageSelect = (file) => {
    if (file && file.type.startsWith('image/')) {
      setSelectedImage(file);
      setPreviewUrl(URL.createObjectURL(file));
      setPredictions(null);
      setExamples([]);
      setError(null);
    } else {
      setError('Please select a valid image file');
    }
  };

  const handleFileInput = (e) => {
    const file = e.target.files[0];
    handleImageSelect(file);
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleImageSelect(e.dataTransfer.files[0]);
    }
  };

  const classifyImage = async () => {
    if (!selectedImage) return;

    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append('image', selectedImage);

    try {
      const response = await axios.post('http://localhost:5000/api/classify', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      setPredictions(response.data.predictions);
      setExamples(response.data.examples);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to classify image. Is the backend running?');
      console.error('Classification error:', err);
    } finally {
      setLoading(false);
    }
  };

  const reset = () => {
    setSelectedImage(null);
    setPreviewUrl(null);
    setPredictions(null);
    setExamples([]);
    setError(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="App">
      <div className="container">
        <header>
          <h1>Texture Pattern Classifier</h1>
          <p>Upload a texture image to classify it into 47 DTD categories</p>
        </header>

        <div className="upload-section">
          {!selectedImage ? (
            <div
              className={`drop-zone ${dragActive ? 'active' : ''}`}
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
              onClick={() => fileInputRef.current.click()}
            >
              <div className="drop-zone-content">
                <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                </svg>
                <p className="drop-zone-title">Drop image here or click to browse</p>
                <p className="drop-zone-subtitle">Supports JPG, PNG, WebP</p>
              </div>
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleFileInput}
                style={{ display: 'none' }}
              />
            </div>
          ) : (
            <div className="preview-section">
              <img src={previewUrl} alt="Selected texture" className="preview-image" />
              <div className="action-buttons">
                <button onClick={classifyImage} disabled={loading} className="btn btn-primary">
                  {loading ? 'Classifying...' : 'Classify Texture'}
                </button>
                <button onClick={reset} className="btn btn-secondary">
                  Upload New Image
                </button>
              </div>
            </div>
          )}
        </div>

        {error && (
          <div className="error-message">
            <strong>Error:</strong> {error}
          </div>
        )}

        {predictions && (
          <div className="results-section">
            <h2>Classification Results</h2>
            <div className="predictions">
              {predictions.map((pred, idx) => (
                <div key={idx} className="prediction-card">
                  <div className="prediction-header">
                    <span className="rank">#{idx + 1}</span>
                    <span className="category">{pred.category}</span>
                  </div>
                  <div className="confidence-bar">
                    <div
                      className="confidence-fill"
                      style={{ width: `${pred.confidence * 100}%` }}
                    />
                  </div>
                  <div className="confidence-text">
                    {(pred.confidence * 100).toFixed(1)}% confidence
                  </div>
                </div>
              ))}
            </div>

            {examples.length > 0 && (
              <div className="examples-section">
                <h3>Example images from "{predictions[0].category}" category:</h3>
                <div className="examples-grid">
                  {examples.map((example, idx) => (
                    <img
                      key={idx}
                      src={`http://localhost:5000/api/example/${example}`}
                      alt={`Example ${idx + 1}`}
                      className="example-image"
                    />
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
