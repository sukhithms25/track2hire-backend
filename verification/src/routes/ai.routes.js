const express = require('express');
const multer = require('multer');
const { protect } = require('../middleware/authMiddleware');
const authorizeRole = require('../middleware/roleMiddleware');
const aiControllers = require('../controllers/ai');

const router = express.Router();
const upload = multer({ storage: multer.memoryStorage() });

router.use(protect);
router.use(authorizeRole('student'));

/**
 * @swagger
 * /api/v1/ai/chat:
 *   post:
 *     summary: Chat with AI mentor
 *     tags: [AI]
 *     security:
 *       - bearerAuth: []
 *     requestBody:
 *       required: true
 *       content:
 *         application/json:
 *           schema:
 *             type: object
 *             required: [message]
 *             properties:
 *               message: { type: string }
 *     responses:
 *       200:
 *         description: AI response
 *       400:
 *         description: Missing or invalid message
 *       401:
 *         description: Unauthorized — missing or invalid JWT
 *       503:
 *         description: AI service temporarily unavailable
 */
router.post('/chat', aiControllers.chatController);

/**
 * @swagger
 * /api/v1/ai/generate-roadmap:
 *   post:
 *     summary: AI-powered roadmap generation (Detailed)
 *     tags: [AI]
 *     security:
 *       - bearerAuth: []
 *     requestBody:
 *       required: true
 *       content:
 *         application/json:
 *           schema:
 *             type: object
 *             required: [goal]
 *             properties:
 *               goal: { type: string }
 *     responses:
 *       200:
 *         description: Detailed AI roadmap generated
 *       400:
 *         description: Missing or invalid goal
 *       401:
 *         description: Unauthorized — missing or invalid JWT
 *       503:
 *         description: AI service temporarily unavailable
 */
router.post('/generate-roadmap', aiControllers.generateRoadmapController);

/**
 * @swagger
 * /api/v1/ai/analyze-resume:
 *   post:
 *     summary: Deep AI resume analysis
 *     tags: [AI]
 *     security:
 *       - bearerAuth: []
 *     responses:
 *       200:
 *         description: Deep insights generated
 *       400:
 *         description: Missing or unparseable resume input
 *       401:
 *         description: Unauthorized — missing or invalid JWT
 *       503:
 *         description: AI service temporarily unavailable
 */
router.post('/analyze-resume', upload.single('resume'), aiControllers.analyzeResumeController);

/**
 * @swagger
 * /api/v1/ai/recommend:
 *   get:
 *     summary: AI-powered resource recommendations
 *     tags: [AI]
 *     security:
 *       - bearerAuth: []
 *     responses:
 *       200:
 *         description: AI-selected resources
 *       400:
 *         description: Missing topic or text query parameter
 *       401:
 *         description: Unauthorized — missing or invalid JWT
 *       503:
 *         description: AI service temporarily unavailable
 */
router.get('/recommend', aiControllers.recommendResourcesController);

module.exports = router;
