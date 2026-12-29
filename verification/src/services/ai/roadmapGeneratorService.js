const { getModel, toAIServiceError } = require('./getModel');

class RoadmapGeneratorService {
  async generateRoadmap(goal) {
    try {
      const model = getModel();
      const prompt = `Generate a 4-week learning roadmap for a student interested in: ${goal}. Format as JSON with weekNumber, tasks (title, description), and recommended resources. Ensure the response is valid JSON format matching { "roadmap": [ { "weekNumber": 1, "tasks": [ { "title": "...", "description": "..." } ], "resources": ["..."] } ] }. Do not use markdown backticks, just raw JSON.`;

      const result = await model.generateContent(prompt);
      let text = result.response.text();
      text = text.replace(/```json/g, '').replace(/```/g, '').trim();

      return JSON.parse(text).roadmap || [];
    } catch (error) {
      throw toAIServiceError(error, 'RoadmapGeneratorService.generateRoadmap');
    }
  }
}

module.exports = new RoadmapGeneratorService();
