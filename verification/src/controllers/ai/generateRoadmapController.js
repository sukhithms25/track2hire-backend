const roadmapGeneratorService = require('../../services/ai/roadmapGeneratorService');
const catchAsync = require('../../utils/catchAsync');
const AppError = require('../../utils/AppError');
const ApiResponse = require('../../utils/ApiResponse');
const logger = require('../../utils/logger');

module.exports = catchAsync(async (req, res, next) => {
  const { goal } = req.body;

  if (!goal || typeof goal !== 'string' || !goal.trim()) {
    return next(new AppError('Please provide a goal', 400));
  }

  try {
    const roadmap = await roadmapGeneratorService.generateRoadmap(goal.trim());
    res.status(200).json(new ApiResponse(200, { roadmap }, 'Roadmap generated successfully'));
  } catch (error) {
    logger.error(`generateRoadmapController error: ${error.message}`);
    return next(new AppError('AI service temporarily unavailable', 503));
  }
});
