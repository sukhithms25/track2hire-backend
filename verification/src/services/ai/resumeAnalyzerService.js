const { getModel, toAIServiceError } = require('./getModel');

class ResumeAnalyzerService {
  async analyzeFullResume(resumeText, targetRole) {
    try {
      const model = getModel();
      const prompt = `You are an expert technical recruiter and AI auditor. Analyze the following resume text for the target role of "${targetRole}".
Resume Text: """${resumeText}"""

Respond ONLY with a raw JSON object (no markdown, no backticks) with the following exact structure:
{
  "score": 85,
  "skills": ["React", "Node.js", "MongoDB"],
  "gaps": ["Kubernetes", "AWS"],
  "match": "85% match for ${targetRole}"
}`;

      const result = await model.generateContent(prompt);
      let text = result.response.text();
      text = text.replace(/```json/g, '').replace(/```/g, '').trim();

      return JSON.parse(text);
    } catch (error) {
      throw toAIServiceError(error, 'ResumeAnalyzerService.analyzeFullResume');
    }
  }
}

module.exports = new ResumeAnalyzerService();
