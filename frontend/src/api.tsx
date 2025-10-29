import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1",
  withCredentials: true,
});

let csrfToken: string | null = null;

api.interceptors.request.use(
  (config) => {
    if (
      config.method &&
      !["get", "head", "options"].includes(config.method.toLowerCase())
    ) {
      if (csrfToken) {
        config.headers["X-CSRF-Token"] = csrfToken;
      }
    }

    return config;
  },
  (error) => {
    return Promise.reject(error);
  },
);

api.interceptors.response.use(
  (response) => {
    const newCsrfToken = response.headers["x-csrf-token"];
    if (newCsrfToken) {
      csrfToken = newCsrfToken;
    }
    return response;
  },
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const { refreshAccessToken } = await import("./utils");
        await refreshAccessToken();

        return api(originalRequest);
      } catch (refreshError) {
        console.error("Session expired. Please login again.");

        window.location.href = "/login";
        return Promise.reject(refreshError);
      }
    }

    if (error.response?.status === 403) {
      if (error.response?.data?.detail?.includes("CSRF")) {
        console.error("CSRF token validation failed. Please refresh the page.");
      } else if (error.response?.data?.detail?.includes("authenticated")) {
        console.error("Not authenticated. Please login.");
        window.location.href = "/login";
      }
    }

    if (error.response?.status === 429) {
      console.error("Too many requests. Please try again later.");
    }

    return Promise.reject(error);
  },
);

export default api;
