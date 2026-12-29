const User = require('../../models/User');
const Integration = require('../../models/Integration');
const Roadmap = require('../../models/Roadmap');
const Progress = require('../../models/Progress');
const scoringAlgorithmService = require('../../services/scoring/scoringAlgorithmService');
const ApiResponse = require('../../utils/ApiResponse');
const AppError = require('../../utils/AppError');
const catchAsync = require('../../utils/catchAsync');

/**
 * Pure helper to build a stable Student Evidence JSON payload from DB docs.
 * Missing sources always map to null (never throws).
 */
function buildEvidencePayload({ user, integration = null, roadmaps = [], progressCount = 0 }) {
  const skills = Array.isArray(user.skills)
    ? Array.from(new Set(user.skills.filter(Boolean).map(String)))
    : [];

  // Resume evidence (null if neither resumeAnalysis nor resumeUrl exists)
  let resume = null;
  if (user.resumeAnalysis && typeof user.resumeAnalysis === 'object') {
    const ra = user.resumeAnalysis;
    const resumeSkills = Array.isArray(ra.skills)
      ? ra.skills.filter(Boolean).map(String)
      : skills;
    const gaps = Array.isArray(ra.gaps) ? ra.gaps.filter(Boolean).map(String) : [];
    const fitScore =
      typeof ra.score === 'number'
        ? ra.score
        : typeof ra.fitScore === 'number'
        ? ra.fitScore
        : null;
    const summary =
      ra.summary ||
      ra.match ||
      (user.resumeUrl ? 'Resume uploaded and analyzed.' : '');
    resume = { summary, skills: resumeSkills, gaps, fitScore };
  } else if (user.resumeUrl) {
    resume = {
      summary: 'Resume uploaded (analysis pending).',
      skills,
      gaps: [],
      fitScore: null,
    };
  }

  // GitHub evidence
  const hasGithub = Boolean(user.githubConnected || user.githubUsername);
  let github = null;
  if (hasGithub) {
    const topRepos = Array.isArray(user.topRepos)
      ? user.topRepos.slice(0, 10).map((r) => (typeof r === 'string' ? r : r?.name)).filter(Boolean)
      : [];
    const languages = Array.isArray(user.githubLanguages)
      ? user.githubLanguages.filter(Boolean).map(String)
      : [];
    github = {
      connected: true,
      username: user.githubUsername || null,
      repoCount: typeof user.repoCount === 'number' ? user.repoCount : user.publicRepos || 0,
      topRepos,
      languages,
      lastSyncedAt: user.lastGithubSync || integration?.githubSyncedAt || null,
    };
  }

  // LeetCode evidence
  const lcUsername = user.leetcodeUsername || integration?.leetcodeUsername || null;
  const hasLeetcode = Boolean(lcUsername || typeof user.leetcodeSolved === 'number');
  let leetcode = null;
  if (hasLeetcode) {
    leetcode = {
      connected: Boolean(lcUsername || user.lastLeetcodeSync),
      username: lcUsername,
      totalSolved: typeof user.leetcodeSolved === 'number' ? user.leetcodeSolved : 0,
      easy: typeof user.leetcodeEasy === 'number' ? user.leetcodeEasy : 0,
      medium: typeof user.leetcodeMedium === 'number' ? user.leetcodeMedium : 0,
      hard: typeof user.leetcodeHard === 'number' ? user.leetcodeHard : 0,
      lastSyncedAt: user.lastLeetcodeSync || integration?.lastSyncedAt || null,
    };
  }

  // Employability score (reuse scoringAlgorithmService)
  const repoCount = user.repoCount || 0;
  const projectCount = user.resumeAnalysis?.projectCount || 0;
  const leetcodeSolved = user.leetcodeSolved || 0;
  let consistency = 0;
  if (user.lastGithubSync) {
    const daysSinceSync = Math.floor(
      (Date.now() - new Date(user.lastGithubSync).getTime()) / (1000 * 60 * 60 * 24)
    );
    if (daysSinceSync <= 7) consistency = 100;
    else if (daysSinceSync <= 30) consistency = 50;
  }

  const employabilityScore = scoringAlgorithmService.calculateTotalScore({
    codingActivity: Math.min(100, repoCount * 2),
    projects: Math.min(100, projectCount * 15),
    problemSolving: Math.min(100, leetcodeSolved * 2),
    consistency,
  });

  // Progress summary across roadmaps
  let totalTasks = 0;
  let completedTasksFromRoadmaps = 0;
  if (Array.isArray(roadmaps)) {
    for (const rm of roadmaps) {
      if (Array.isArray(rm.tasks)) {
        totalTasks += rm.tasks.length;
        completedTasksFromRoadmaps += rm.tasks.filter((t) => t && t.isCompleted).length;
      }
    }
  }
  const completedTasks = Math.max(completedTasksFromRoadmaps, progressCount || 0);
  const progressPercent =
    totalTasks > 0 ? Math.min(100, Math.round((completedTasks / totalTasks) * 100)) : 0;

  return {
    studentId: String(user._id || user.id),
    name: `${user.firstName || ''} ${user.lastName || ''}`.trim() || 'Student',
    targetRole: user.careerGoal || null,
    skills,
    resume,
    github,
    leetcode,
    employabilityScore,
    progressSummary: {
      completedTasks,
      totalTasks,
      progressPercent,
    },
    generatedAt: new Date().toISOString(),
  };
}

const getEvidenceController = catchAsync(async (req, res, next) => {
  const user = await User.findById(req.user.id).lean();
  if (!user) {
    return next(new AppError('User not found', 404));
  }

  const [integration, roadmaps, progressCount] = await Promise.all([
    Integration.findOne({ studentId: user._id }).lean().catch(() => null),
    Roadmap.find({ studentId: user._id }).lean().catch(() => []),
    Progress.countDocuments({ studentId: user._id }).catch(() => 0),
  ]);

  const evidence = buildEvidencePayload({
    user,
    integration,
    roadmaps,
    progressCount,
  });

  return res
    .status(200)
    .json(new ApiResponse(200, evidence, 'Student evidence fetched successfully'));
});

getEvidenceController.buildEvidencePayload = buildEvidencePayload;

module.exports = getEvidenceController;
