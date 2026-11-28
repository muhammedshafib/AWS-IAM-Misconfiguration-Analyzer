const API_BASE_URL =
    import.meta.env.VITE_API_BASE_URL ||
    "http://127.0.0.1:8000";


function getApiKey() {
    let apiKey = sessionStorage.getItem("iam_api_key");

    if (!apiKey) {
        apiKey = window.prompt(
            "Enter your IAM Analyzer API key:"
        );

        if (!apiKey || !apiKey.trim()) {
            throw new Error("API key is required.");
        }

        apiKey = apiKey.trim();

        sessionStorage.setItem("iam_api_key", apiKey);
    }

    return apiKey;
}


async function apiRequest(path, options = {}) {
    const apiKey = getApiKey();

    const response = await fetch(
        `${API_BASE_URL}${path}`,
        {
            ...options,
            headers: {
                ...(options.headers || {}),
                "Content-Type": "application/json",
                "X-API-Key": apiKey
            }
        }
    );

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        if (response.status === 401) {
            sessionStorage.removeItem("iam_api_key");
        }

        throw new Error(
            data.detail || `API request failed: ${response.status}`
        );
    }

    return data;
}


// Test AWS connection.
export function testAWSConnection(profileName = "iam-analyzer") {
    return apiRequest("/api/connection/test", {
        method: "POST",
        body: JSON.stringify({
            profile_name: profileName
        })
    });
}


// Start IAM scan.
export function startIAMScan(profileName = "iam-analyzer") {
    return apiRequest("/api/scan/start", {
        method: "POST",
        body: JSON.stringify({
            profile_name: profileName
        })
    });
}


// Get latest scan.
export function getLatestScan() {
    return apiRequest("/api/scan/latest");
}


// Get scan history.
export function getScanHistory(limit = 50) {
    return apiRequest(
        `/api/scan/history?limit=${limit}`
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
            body: JSON.stringify({ status })
        }
    );
}


// Clear the key from this browser tab's session.
export function logout() {
    sessionStorage.removeItem("iam_api_key");
}