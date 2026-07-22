import { apiRequest } from "./client";
import type { AskResponse } from "../types/api";

export function askQuestion(
  question: string,
  category: string,
): Promise<AskResponse> {
  return apiRequest<AskResponse>("/ai/ask", {
    method: "POST",
    body: { question, category: category || null },
  });
}
