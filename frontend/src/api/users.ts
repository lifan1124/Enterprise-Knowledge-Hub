import { apiRequest } from "./client";
import type { UserPublic } from "../types/api";

export interface PasswordChangePayload {
  current_password: string;
  new_password: string;
}

export interface ManagedUserPayload {
  email: string;
  name: string;
  password: string;
  role: "member" | "editor" | "admin";
}

export interface ManagedUserUpdatePayload {
  role: "member" | "editor" | "admin";
  is_active: boolean;
}

export function getCurrentUser(): Promise<UserPublic> {
  return apiRequest<UserPublic>("/users/me");
}

export function changePassword(
  payload: PasswordChangePayload,
): Promise<{ message: string }> {
  return apiRequest<{ message: string }>("/users/me/password", {
    method: "PUT",
    body: payload,
  });
}

export function getUsers(): Promise<UserPublic[]> {
  return apiRequest<UserPublic[]>("/users/");
}

export function createManagedUser(
  payload: ManagedUserPayload,
): Promise<UserPublic> {
  return apiRequest<UserPublic>("/users/", {
    method: "POST",
    body: payload,
  });
}

export function updateManagedUser(
  userId: string,
  payload: ManagedUserUpdatePayload,
): Promise<UserPublic> {
  return apiRequest<UserPublic>(`/users/${userId}`, {
    method: "PUT",
    body: payload,
  });
}

export function resetManagedUserPassword(
  userId: string,
  newPassword: string,
): Promise<{ message: string }> {
  return apiRequest<{ message: string }>(`/users/${userId}/password`, {
    method: "PUT",
    body: { new_password: newPassword },
  });
}
