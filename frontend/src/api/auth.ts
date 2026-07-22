import {
  apiRequest,
  clearAccessToken,
  setAccessToken,
} from "./client";

export interface LoginPayload {
  email: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  email: string;
}

export interface RegisterPayload {
  email: string;
  password: string;
  name: string;
}

export interface RegisterResponse {
  id: string;
  email: string;
  name: string;
  message: string;
}

export interface MessageResponse {
  message: string;
}

export async function login(payload: LoginPayload): Promise<LoginResponse> {
  const response = await apiRequest<LoginResponse>("/auth/login", {
    method: "POST",
    body: payload,
  });

  setAccessToken(response.access_token);
  return response;
}

export function register(payload: RegisterPayload): Promise<RegisterResponse> {
  return apiRequest<RegisterResponse>("/auth/register", {
    method: "POST",
    body: payload,
  });
}

export async function logout(): Promise<MessageResponse | undefined> {
  try {
    return await apiRequest<MessageResponse>("/auth/logout", {
      method: "POST",
    });
  } finally {
    clearAccessToken();
  }
}
