/*
 * Ingestion Service
 *
 * Exposes a simple REST API for submitting new analysis requests.  This
 * implementation stores all requests in an in‑memory object and forwards
 * work to the Python analysis service via HTTP.  For a production
 * deployment you would replace the in‑memory store with a relational
 * database (see docs/04_database) and dispatch jobs via a message queue.
 */

require('dotenv').config();
const express = require('express');
const { v4: uuidv4 } = require('uuid');
const axios = require('axios');

const app = express();
app.use(express.json());

// Configuration
const PORT = process.env.PORT || 3001;
const ANALYSIS_SERVICE_URL = process.env.ANALYSIS_SERVICE_URL || 'http://localhost:8000/analyze';
const LOG_LEVEL = process.env.LOG_LEVEL || 'info';

// Very naive in‑memory store for analysis requests
const requests = {};

/**
 * POST /analysis
 *
 * Accepts a new analysis request.  Validates inputs, assigns a unique
 * identifier, stores the request in memory, and forwards the work to
 * the analysis service.  Returns HTTP 202 to indicate asynchronous
 * processing.
 */
app.post('/analysis', async (req, res) => {
  try {
    const { url, businessDescription, priority } = req.body;
    if (!url || !businessDescription) {
      return res.status(400).json({ error: 'Both "url" and "businessDescription" fields are required.' });
    }
    // Generate a new identifier and store the request
    const analysisId = uuidv4();
    const record = {
      id: analysisId,
      url,
      businessDescription,
      priority: priority || 'standard',
      status: 'accepted',
      createdAt: new Date().toISOString()
    };
    requests[analysisId] = record;

    // Fire‑and‑forget call to the analysis service.  Do not block the
    // response on this call; any errors will be logged but not sent to
    // the client.  This keeps the ingestion API responsive.
    axios.post(ANALYSIS_SERVICE_URL, {
      analysis_id: analysisId,
      url,
      business_description: businessDescription,
      priority: priority || 'standard'
    }).catch((err) => {
      console.error('[Ingestion] error forwarding to analysis service:', err.message);
    });

    return res.status(202).json({
      analysisId,
      status: record.status,
      trackingUrl: `/analysis/${analysisId}`
    });
  } catch (err) {
    console.error('[Ingestion] internal error:', err);
    return res.status(500).json({ error: 'Internal server error' });
  }
});

/**
 * GET /analysis/:analysisId
 *
 * Retrieve the current status of an analysis request.  Returns 404
 * if the ID is not found.  In a real system this would also return
 * analysis results once completed.
 */
app.get('/analysis/:analysisId', (req, res) => {
  const { analysisId } = req.params;
  const record = requests[analysisId];
  if (!record) {
    return res.status(404).json({ error: 'Analysis not found' });
  }
  return res.json(record);
});

// Health check endpoint for readiness/liveness probes
app.get('/health', (req, res) => {
  res.json({ status: 'ok' });
});

app.listen(PORT, () => {
  console.log(`Ingestion service listening on port ${PORT}`);
});