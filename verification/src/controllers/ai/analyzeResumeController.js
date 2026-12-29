const resumeAnalyzerService = require('../../services/ai/resumeAnalyzerService');
const catchAsync = require('../../utils/catchAsync');
const AppError = require('../../utils/AppError');
const ApiResponse = require('../../utils/ApiResponse');
const logger = require('../../utils/logger');
const pdfParse = require('pdf-parse');

module.exports = catchAsync(async (req, res, next) => {
  let resumeText = req.body.resumeText;

  // If a file was uploaded, parse the PDF
  if (req.file) {
    try {
      const pdfData = await pdfParse(req.file.buffer);
      resumeText = pdfData.text;
    } catch (err) {
      return next(new AppError('Failed to parse uploaded PDF file', 400));
    }
  }

  if (!resumeText || typeof resumeText !== 'string' || !resumeText.trim()) {
    return next(new AppError('Please provide a resume PDF file or resumeText', 400));
  }

  try {
    const analysis = await resumeAnalyzerService.analyzeFullResume(
      resumeText.trim(),
      req.body.targetRole || 'Software Developer'
    );

    res.status(200).json(new ApiResponse(200, { analysis }, 'Resume analyzed successfully'));
  } catch (error) {
    logger.error(`analyzeResumeController error: ${error.message}`);
    return next(new AppError('AI service temporarily unavailable', 503));
  }
});
