const chatbotService = require('../../services/ai/chatbotService');
const catchAsync = require('../../utils/catchAsync');
const AppError = require('../../utils/AppError');
const ApiResponse = require('../../utils/ApiResponse');
const logger = require('../../utils/logger');

module.exports = catchAsync(async (req, res, next) => {
  const { message } = req.body;
  if (!message || typeof message !== 'string' || !message.trim()) {
    return next(new AppError('Please provide a message', 400));
  }

  try {
    const reply = await chatbotService.chat(message.trim());
    res.status(200).json(new ApiResponse(200, { reply }, 'AI response generated'));
  } catch (error) {
    logger.error(`chatController error: ${error.message}`);
    return next(new AppError('AI service temporarily unavailable', 503));
  }
});
