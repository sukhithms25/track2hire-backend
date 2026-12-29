const { getModel, toAIServiceError } = require('./getModel');

class ChatbotService {
  async chat(message, history = []) {
    try {
      const model = getModel();
      const prompt = `You are an expert AI academic mentor for a student. Reply helpfully and concisely to this message: "${message}"`;
      const result = await model.generateContent(prompt);
      const response = result.response;
      return response.text();
    } catch (error) {
      throw toAIServiceError(error, 'ChatbotService.chat');
    }
  }
}

module.exports = new ChatbotService();
