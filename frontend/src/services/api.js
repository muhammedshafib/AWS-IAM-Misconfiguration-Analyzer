const API_BASE_URL =
    import.meta.env.VITE_API_BASE_URL ||
    "http://127.0.0.1:8000";


async function apiRequest(path, options = {}) {
    const response = await fetch(
        `${API_BASE_URL}${path}`,
        {
            ...options,
            headers: {
                "Content-Type": "application/json",
                ...(options.headers || {}),
            },
            cache: "no-store",
            // Send/receive the private session cookie.
            credentials: "include",
        }
    );

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(
            data.detail || `API request failed: ${response.status}`
        );
    }

    return data;
}


// Test AWS credentials entered in the frontend.
export function testAWSConnection(credentials) {
    return apiRequest("/api/connection/test", {
        method: "POST",
        body: JSON.stringify(credentials),
    });
}


// Start an IAM scan using the entered AWS credentials.
export function startIAMScan(credentials) {
    return apiRequest("/api/scan/start", {
        method: "POST",
        body: JSON.stringify(credentials),
    });
}


// Get latest scan.
export function getLatestScan() {
    return apiRequest("/api/scan/latest");
}


// Get scan history.
export function getScanHistory(limit = 50) {
    return apiRequest(
        `/api/scan/history?limit=${encodeURIComponent(limit)}`
    );
}


// Get findings.
export function getFindings(filters = {}) {
    const params = new URLSearchParams();

    Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null && value !== "") {
            params.append(key, value);
        }
    });

    const query = params.toString();

    return apiRequest(
        `/api/findings${query ? `?${query}` : ""}`
    );
}


// Update finding status.
export function updateFindingStatus(findingId, status) {
    return apiRequest(
        `/api/findings/${encodeURIComponent(findingId)}/status`,
        {
            method: "PATCH",
            body: JSON.stringify({ status }),
        }
    );
}