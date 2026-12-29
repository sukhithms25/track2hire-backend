const { GoogleGenerativeAI } = require('@google/generative-ai');
const AppError = require('../../utils/AppError');
const logger = require('../../utils/logger');

let cachedClient = null;
let cachedApiKey = null;

/**
 * Returns a configured Gemini GenerativeModel instance.
 * Reads AI_MODEL and GEMINI_API_KEY strictly from environment variables.
 * Never hardcodes model names.
 *
 * @param {object} [generationConfig] - Optional Gemini generationConfig object
 * @returns {import('@google/generative-ai').GenerativeModel}
 */
const getModel = (generationConfig) => {
  const modelName = process.env.AI_MODEL && process.env.AI_MODEL.trim();
  const apiKey = process.env.GEMINI_API_KEY && process.env.GEMINI_API_KEY.trim();

  if (!modelName) {
    logger.error('AI configuration error: AI_MODEL environment variable is missing.');
    throw new AppError('AI service temporarily unavailable', 503);
  }

  if (!apiKey) {
    logger.error('AI configuration error: GEMINI_API_KEY environment variable is missing.');
    throw new AppError('AI service temporarily unavailable', 503);
  }

  if (!cachedClient || cachedApiKey !== apiKey) {
    cachedClient = new GoogleGenerativeAI(apiKey);
    cachedApiKey = apiKey;
  }

  const options = { model: modelName };
  if (generationConfig) {
    options.generationConfig = generationConfig;
  }

  return cachedClient.getGenerativeModel(options);
};

/**
 * Logs full upstream AI error details server-side and returns a clean 503 AppError
 * without leaking upstream URLs, keys, or model names.
 *
 * @param {Error} error
 * @param {string} context
 * @returns {AppError}
 */
const toAIServiceError = (error, context) => {
  if (error instanceof AppError && error.statusCode === 503) {
    return error;
  }
  logger.error(`Upstream AI error in ${context}: ${error.message}`, {
    stack: error.stack,
  });
  return new AppError('AI service temporarily unavailable', 503);
};

module.exports = { getModel, toAIServiceError };
