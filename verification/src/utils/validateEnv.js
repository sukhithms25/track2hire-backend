const envSchema = require('../config/envSchema');
const logger = require('./logger');

const validateEnv = () => {
  const { error, value } = envSchema.validate(process.env, {
    abortEarly: false,
    allowUnknown: true,
    stripUnknown: false,
  });

  if (error) {
    console.error('❌ Environment Variable Validation Failed!\n');
    error.details.forEach((detail) => {
      console.error(`  • ${detail.path.join('.')}: ${detail.message}`);
    });
    process.exit(1);
  }

  // Merged AI provider checks (formerly duplicated in src/config/validateEnv.js).
  // Warn at startup instead of exiting so AI routes can return a clean 503 when unconfigured.
  const provider = (process.env.AI_PROVIDER || 'openai').toLowerCase();
  if (provider === 'gemini') {
    if (!process.env.GEMINI_API_KEY) {
      logger.warn('AI_PROVIDER=gemini but GEMINI_API_KEY is not set; /ai/* routes will return 503.');
    }
    if (!process.env.AI_MODEL) {
      logger.warn('AI_PROVIDER=gemini but AI_MODEL is not set; /ai/* routes will return 503.');
    }
  } else if (provider === 'openai' && !process.env.OPENAI_API_KEY) {
    logger.warn('AI_PROVIDER=openai but OPENAI_API_KEY is not set; AI calls will fail with 503.');
  }

  return value;
};

module.exports = validateEnv;
