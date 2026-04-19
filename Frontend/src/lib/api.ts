import Cookies from "js-cookie";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface FetchOptions extends RequestInit {
  params?: Record<string, string>;
}

let isRefreshing = false;
let refreshSubscribers: ((token: string) => void)[] = [];

function onTokenRefreshed(token: string) {
  refreshSubscribers.forEach((callback) => {
    callback(token);
  });
  refreshSubscribers = [];
}

function addRefreshSubscriber(callback: (token: string) => void) {
  refreshSubscribers.push(callback);
}

async function handleUnauthorizedSession() {
  Cookies.remove("access_token");
  Cookies.remove("refresh_token");

  try {
    const { useUserStore } = await import("@/store/useUserStore");
    useUserStore.getState().logout();
  } catch (error) {
    console.error("Failed to clear user session", error);
  }

  if (
    typeof window !== "undefined" &&
    !["/login", "/register"].includes(window.location.pathname)
  ) {
    window.location.replace("/login");
  }
}

export async function fetchApi(endpoint: string, options: FetchOptions = {}) {
  const { params, headers, ...rest } = options;

  // Create URL with query params
  let url = `${BASE_URL}${endpoint}`;
  if (params) {
    const searchParams = new URLSearchParams(params);
    url += `?${searchParams.toString()}`;
  }

  const accessToken = Cookies.get("access_token");

  const config: RequestInit = {
    ...rest,
    headers: {
      "Content-Type": "application/json",
      ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}),
      ...headers,
    },
  };

  const response = await fetch(url, config);

  // Handle 401 Unauthorized
  if (response.status === 401) {
    const refreshToken = Cookies.get("refresh_token");

    if (refreshToken) {
      if (!isRefreshing) {
        isRefreshing = true;

        try {
          const refreshRes = await fetch(`${BASE_URL}/api/auth/refresh`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ refresh_token: refreshToken }),
          });

          if (refreshRes.ok) {
            const data = await refreshRes.json();
            const newToken = data.access_token;
            const newRefresh = data.refresh_token;

            Cookies.set("access_token", newToken, { expires: 7 });
            if (newRefresh) {
              Cookies.set("refresh_token", newRefresh, { expires: 30 });
            }

            isRefreshing = false;
            onTokenRefreshed(newToken);

            // Retry the original request
            return fetchApi(endpoint, {
              ...options,
              headers: {
                ...headers,
                Authorization: `Bearer ${newToken}`,
              },
            });
          }
        } catch (error) {
          console.error("Session refresh failed", error);
        } finally {
          isRefreshing = false;
        }
      } else {
        // Wait for refreshing to complete and retry
        return new Promise((resolve) => {
          addRefreshSubscriber((token) => {
            resolve(
              fetchApi(endpoint, {
                ...options,
                headers: {
                  ...headers,
                  Authorization: `Bearer ${token}`,
                },
              }),
            );
          });
        });
      }
    }

    await handleUnauthorizedSession();
  }

  return response;
}
