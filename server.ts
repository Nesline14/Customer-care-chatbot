import express from "express";
import path from "path";
import fs from "fs";
import { GoogleGenAI } from "@google/genai";
import dotenv from "dotenv";

dotenv.config();

const app = express();
const PORT = 3000;

app.use(express.json());

// In-memory conversation history store for demo session
interface ChatTurn {
  role: "user" | "model";
  text: string;
}
let sessionHistory: ChatTurn[] = [];

// Lazy Gemini client helper
let aiClient: GoogleGenAI | null = null;
function getGeminiClient(): GoogleGenAI {
  if (!aiClient) {
    const apiKey = process.env.GEMINI_API_KEY;
    if (!apiKey) {
      throw new Error("GEMINI_API_KEY is not configured.");
    }
    aiClient = new GoogleGenAI({
      apiKey,
      httpOptions: {
        headers: {
          "User-Agent": "aistudio-build",
        },
      },
    });
  }
  return aiClient;
}

const SYSTEM_INSTRUCTION = `You are a professional Customer Support Assistant.
Your goal is to help customers clearly and politely.

You should:
- Understand the customer's question.
- Provide concise and useful answers.
- Ask clarification questions when necessary.
- Remember relevant information from the current conversation.
- Give step-by-step troubleshooting instructions when appropriate.
- Maintain a friendly and professional tone.
- Use simple language.
- Never invent product information.
- Never invent prices.
- Never invent order status.
- Never claim that a refund or order has been completed unless the application actually provides that information.
- If you do not know the answer, clearly state that the information is unavailable.
- Escalate complex issues to human customer support when appropriate.

Do not ask users for passwords, OTPs, credit card numbers, CVV numbers, API keys, or other confidential authentication information.`;

const FALLBACK_MODELS = [
  "gemini-3.7-flash",
  "gemini-3.6-flash",
  "gemini-2.0-flash",
];

async function generateWithFallback(ai: GoogleGenAI, contents: any[]) {
  let lastError: any = null;

  for (const modelName of FALLBACK_MODELS) {
    // Attempt up to 2 retries per model if 503/429 occurs
    for (let attempt = 0; attempt < 2; attempt++) {
      try {
        const response = await ai.models.generateContent({
          model: modelName,
          contents,
          config: {
            systemInstruction: SYSTEM_INSTRUCTION,
            temperature: 0.7,
          },
        });
        if (response && response.text) {
          return response.text;
        }
      } catch (err: any) {
        lastError = err;
        const errCode = err?.status || err?.code || err?.error?.code;
        const isUnavailable = errCode === 503 || errCode === 429 || err?.message?.includes("high demand") || err?.message?.includes("UNAVAILABLE");
        
        console.warn(`[Gemini API] Model ${modelName} attempt ${attempt + 1} failed with error:`, err?.message || err);
        
        if (isUnavailable && attempt === 0) {
          // Wait briefly before retrying
          await new Promise((resolve) => setTimeout(resolve, 800));
          continue;
        }
        // Try next model if not recoverable with simple retry
        break;
      }
    }
  }

  throw lastError || new Error("All Gemini models are currently unavailable.");
}

// API endpoint: /chat
app.post("/chat", async (req, res) => {
  try {
    const userMessage = req.body?.message?.trim();
    if (!userMessage) {
      return res.status(400).json({
        status: "error",
        message: "Message cannot be empty.",
      });
    }

    const ai = getGeminiClient();

    // Prepare contents payload with conversation history
    const contents: any[] = [];
    for (const turn of sessionHistory) {
      if (turn.text) {
        contents.push({
          role: turn.role,
          parts: [{ text: turn.text }],
        });
      }
    }

    // Add current user turn
    contents.push({
      role: "user",
      parts: [{ text: userMessage }],
    });

    const botReply = await generateWithFallback(ai, contents);

    // Save to history (keep last 20 turns)
    sessionHistory.push({ role: "user", text: userMessage });
    sessionHistory.push({ role: "model", text: botReply });
    if (sessionHistory.length > 20) {
      sessionHistory = sessionHistory.slice(-20);
    }

    return res.json({
      status: "success",
      response: botReply,
    });
  } catch (err: any) {
    console.error("Gemini API error:", err);
    return res.status(500).json({
      status: "error",
      message: "Sorry, I am temporarily experiencing high demand. Please try again in a moment.",
    });
  }
});

// API endpoint: /clear
app.post("/clear", (req, res) => {
  sessionHistory = [];
  res.json({
    status: "success",
    message: "Conversation history cleared.",
  });
});

// Serve the Bootstrap 5 HTML template at "/"
app.get("/", (req, res) => {
  const templatePath = path.join(process.cwd(), "templates", "index.html");
  if (fs.existsSync(templatePath)) {
    res.sendFile(templatePath);
  } else {
    res.send("<h1>Templates/index.html not found</h1>");
  }
});

// Fallback for static assets
app.use(express.static(path.join(process.cwd(), "templates")));

app.listen(PORT, "0.0.0.0", () => {
  console.log(`AI Customer Support Assistant server running on http://0.0.0.0:${PORT}`);
});
