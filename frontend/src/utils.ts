import Cookies from "js-cookie";
import api from "@/api";

export const isAuthenticated = () => {
  return !!Cookies.get("access_token");
};

export const logout = async () => {
  try {
    await api.post("/auth/logout");

    return true;
  } catch (error) {
    console.error("Logout failed:", error);
    return false;
  }
};

export const refreshAccessToken = async () => {
  try {
    const refresh_token = Cookies.get("refresh_token");
    if (!refresh_token) {
      throw new Error("No refresh token available");
    }

    const body = { token: String(refresh_token) };
    const response = await api.post("/auth/refresh_token", body, {
      headers: {
        "Content-Type": "application/json",
      },
    });

    return true;
  } catch (error) {
    console.error("Failed to refresh access token");
    throw error;
  }
};
