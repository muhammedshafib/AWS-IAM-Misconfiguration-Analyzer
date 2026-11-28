const API_BASE_URL =
    import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";


async function apiRequest(endpoint, options = {}) {
    let response;

    try {
        response = await fetch(`${API_BASE_URL}${endpoint}`, {
            ...options,
            headers: {
                "Content-Type": "application/json",
                ...options.headers,
            },
        });
    } catch {
        throw new Error(
            "Cannot connect to the backend. Check whether FastAPI is running."
        );
    }

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        const message =
            typeof data.detail === "string"
                ? data.detail
                : data.detail?.message || "The API request failed.";

        throw new Error(message);
    }

    return data;
}


// Test AWS connection
export function testAWSConnection(profileName) {
    return apiRequest("/api/connection/test", {
        method: "POST",
        body: JSON.stringify({
            profile_name: profileName,
        }),
    });
}


// Start a new IAM scan
export function startIAMScan(profileName) {
    return apiRequest("/api/scan/start", {
        method: "POST",
        body: JSON.stringify({
            profile_name: profileName,
        }),
    });
}


// Retrieve latest scan
export function getLatestScan() {
    return apiRequest("/api/scan/latest");
}


// Retrieve findings with optional filters
export function getFindings(filters = {}) {
    const params = new URLSearchParams();

    Object.entries(filters).forEach(([key, value]) => {
        if (value) {
            params.append(key, value);
        }
    });

    const query = params.toString();

    return apiRequest(
        `/api/findings${query ? `?${query}` : ""}`
    );
}

export async function getScanHistory(limit = 50) {
    return apiRequest(`/api/scan/history?limit=${limit}`);
}


export async function updateFindingStatus(
    findingId,
    status
) {
    return apiRequest(
        `/api/findings/${encodeURIComponent(findingId)}/status`,
        {
            method: "PATCH",
            body: JSON.stringify({
                status,
            }),
        }
    );
}