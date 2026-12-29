
require("dotenv").config();

async function testGemini() {
  const apiKey = process.env.GEMINI_API_KEY;
  const model = process.env.AI_MODEL || "gemini-2.5-flash";

  if (!apiKey) {
    console.error("FAILED: GEMINI_API_KEY is missing.");
    process.exit(1);
  }

  try {
    console.log("Testing Gemini API...");

    const response = await fetch(
      `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${apiKey}`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          contents: [{
            parts: [{
              text: "Reply with: Track2Hire Gemini connection successful."
            }]
          }]
        })
      }
    );

    const data = await response.json();

    if (!response.ok) {
      console.error("API ERROR:", response.status);
      console.error(data.error?.message || data);
      process.exit(1);
    }

    console.log("\nSUCCESS! Gemini API is working.");
    console.log(
      "Gemini response:",
      data.candidates?.[0]?.content?.parts?.[0]?.text
    );

  } catch (error) {
    console.error("CONNECTION FAILED:", error.message);
    process.exit(1);
  }
}

testGemini();
