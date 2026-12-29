const { OpenAI } = require('openai');
const { getModel, toAIServiceError } = require('../services/ai/getModel');
const logger = require('../utils/logger');

const isGemini = process.env.AI_PROVIDER === 'gemini';

if (!process.env.OPENAI_API_KEY && !isGemini) {
  logger.warn('AI_PROVIDER is openai but OPENAI_API_KEY is not set');
}

let aiClient;

if (isGemini) {
  // OpenAI-compatible wrapper backed by the shared getModel() helper
  aiClient = {
    chat: {
      completions: {
        create: async ({ messages, response_format }) => {
          try {
            const generationConfig = {
              responseMimeType:
                response_format && response_format.type === 'json_object'
                  ? 'application/json'
                  : 'text/plain',
            };
            const aiModel = getModel(generationConfig);

            let fullPrompt = '';
            for (const msg of messages) {
              fullPrompt += `${msg.role.toUpperCase()}: ${msg.content}\n`;
            }

            const result = await aiModel.generateContent(fullPrompt);
            const responseText = result.response.text();

            return {
              choices: [
                {
                  message: {
                    content: responseText,
                  },
                },
              ],
            };
          } catch (error) {
            throw toAIServiceError(error, 'openai.geminiWrapper');
          }
        },
      },
    },
  };
} else {
  // Use standard OpenAI client
  aiClient = new OpenAI({
    apiKey: process.env.OPENAI_API_KEY || 'dummy_key_for_build',
  });
}

module.exports = aiClient;
