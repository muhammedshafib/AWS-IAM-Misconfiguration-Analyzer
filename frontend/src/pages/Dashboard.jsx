import { useEffect, useMemo, useState } from "react";
import {
    Activity,
    AlertTriangle,
    CheckCircle2,
    FileWarning,
    KeyRound,
    RefreshCw,
    Search,
    ShieldCheck,
    Users,
    Play,
    Cloud,
} from "lucide-react";

import {
    testAWSConnection,
    startIAMScan,
    getLatestScan,
} from "../services/api";

import StatCard from "../components/StatCard";
import RiskCard from "../components/RiskCard";
import FindingsTable from "../components/FindingsTable";
import FindingDetails from "../components/FindingDetails";
import ScanHistory from "../components/ScanHistory";

export default function Dashboard({ activePage }) {
    const [profileName, setProfileName] = useState("iam-analyzer");

    const [scan, setScan] = useState(null);
    const [findings, setFindings] = useState([]);

    const [selectedFinding, setSelectedFinding] = useState(null);

    const [severityFilter, setSeverityFilter] = useState("all");
    const [searchTerm, setSearchTerm] = useState("");

    const [connectionStatus, setConnectionStatus] = useState("unknown");
    const [busy, setBusy] = useState(false);

    const [error, setError] = useState("");
    const [message, setMessage] = useState("");

    const result = scan?.result;
    const risk = result?.risk_summary;

    async function loadLatestScan() {
        try {
            const latest = await getLatestScan();

            setScan(latest);
            setFindings(latest.result?.findings || []);
            setError("");
        } catch (err) {
            // A 404 is normal before the first scan.
            setScan(null);
            setFindings([]);
        }
    }

    useEffect(() => {
        loadLatestScan();
    }, []);

    async function handleConnectionTest() {
        setBusy(true);
        setError("");
        setMessage("");

        try {
            await testAWSConnection(profileName);

            setConnectionStatus("connected");
            setMessage("AWS connection verified successfully.");
        } catch (err) {
            setConnectionStatus("failed");
            setError(err.message);
        } finally {
            setBusy(false);
        }
    }

    async function handleStartScan() {
        setBusy(true);
        setError("");
        setMessage("");
        setSelectedFinding(null);

        try {
            const response = await startIAMScan(profileName);

            setScan(response);
            setFindings(response.result?.findings || []);
            setConnectionStatus("connected");
            setMessage("IAM security scan completed successfully.");
        } catch (err) {
            setError(err.message);
        } finally {
            setBusy(false);
        }
    }

    const filteredFindings = useMemo(() => {
        return findings.filter((finding) => {
            const matchesSeverity =
                severityFilter === "all" ||
                finding.severity === severityFilter;

            const search = searchTerm.toLowerCase();

            const matchesSearch =
                !search ||
                finding.title?.toLowerCase().includes(search) ||
                finding.resource_name?.toLowerCase().includes(search) ||
                finding.check_id?.toLowerCase().includes(search);

            return matchesSeverity && matchesSearch;
        });
    }, [findings, severityFilter, searchTerm]);

    const severityCounts = risk?.severity_counts || {};

    const totalResources =
        Object.values(result?.summary?.resources_analyzed || {})
            .reduce((sum, value) => sum + value, 0);

    return (
        <div className="dashboard-content">
            {error && (
                <div className="alert alert-error">
                    <AlertTriangle size={18} />
                    {error}
                </div>
            )}

            {message && (
                <div className="alert alert-success">
                    <CheckCircle2 size={18} />
                    {message}
                </div>
            )}

            {activePage === "dashboard" && (
                <>
                    <section className="welcome-section">
                        <div>
                            <span className="eyebrow">SECURITY OVERVIEW</span>
                            <h2>IAM Security Dashboard</h2>
                            <p>
                                Monitor AWS identity permissions, access risks,
                                and security misconfigurations.
                            </p>
                        </div>

                        <button
                            className="primary-button"
                            onClick={handleStartScan}
                            disabled={busy}
                        >
                            {busy ? (
                                <RefreshCw className="spin" size={17} />
                            ) : (
                                <Play size={17} />
                            )}

                            {busy ? "Scanning AWS..." : "Start New Scan"}
                        </button>
                    </section>

                    <RiskCard risk={risk} />

                    <section className="stats-grid">
                        <StatCard
                            title="Total Findings"
                            value={risk?.total_findings ?? 0}
                            icon={FileWarning}
                            tone="blue"
                            description="Detected security issues"
                        />

                        <StatCard
                            title="Critical Findings"
                            value={severityCounts.critical ?? 0}
                            icon={AlertTriangle}
                            tone="red"
                            description="Require urgent review"
                        />

                        <StatCard
                            title="High Findings"
                            value={severityCounts.high ?? 0}
                            icon={ShieldCheck}
                            tone="orange"
                            description="Require priority review"
                        />

                        <StatCard
                            title="Resources Analyzed"
                            value={totalResources}
                            icon={Users}
                            tone="green"
                            description="Collected IAM resources"
                        />
                    </section>

                    <section className="panel">
                        <div className="panel-heading">
                            <div>
                                <span className="eyebrow">DETECTION RESULTS</span>
                                <h2>Recent Security Findings</h2>
                            </div>

                            <button
                                className="secondary-button"
                                onClick={loadLatestScan}
                            >
                                <RefreshCw size={15} />
                                Refresh
                            </button>
                        </div>

                        <FindingFilters
                            searchTerm={searchTerm}
                            setSearchTerm={setSearchTerm}
                            severityFilter={severityFilter}
                            setSeverityFilter={setSeverityFilter}
                        />

                        <FindingsTable
                            findings={filteredFindings.slice(0, 8)}
                            onSelect={setSelectedFinding}
                        />
                    </section>
                </>
            )}

            {activePage === "findings" && (
                <section className="panel">
                    <div className="panel-heading">
                        <div>
                            <span className="eyebrow">SECURITY ANALYSIS</span>
                            <h2>All Security Findings</h2>
                        </div>
                    </div>

                    <FindingFilters
                        searchTerm={searchTerm}
                        setSearchTerm={setSearchTerm}
                        severityFilter={severityFilter}
                        setSeverityFilter={setSeverityFilter}
                    />

                    <FindingsTable
                        findings={filteredFindings}
                        onSelect={setSelectedFinding}
                    />
                </section>
            )}

            {activePage === "scan" && (
                <section className="panel scan-panel">
                    <span className="eyebrow">AWS IAM ASSESSMENT</span>
                    <h2>Start a Security Scan</h2>

                    <p>
                        Connect using a locally configured AWS CLI profile.
                        The analyzer uses the backend AWS credentials and
                        performs read-only assessment operations.
                    </p>

                    <label className="field-label">
                        AWS CLI Profile Name
                    </label>

                    <input
                        className="text-input"
                        value={profileName}
                        onChange={(event) => setProfileName(event.target.value)}
                        placeholder="iam-analyzer"
                    />

                    <div className="scan-actions">
                        <button
                            className="secondary-button"
                            onClick={handleConnectionTest}
                            disabled={busy || !profileName.trim()}
                        >
                            <Cloud size={17} />
                            Test AWS Connection
                        </button>

                        <button
                            className="primary-button"
                            onClick={handleStartScan}
                            disabled={busy || !profileName.trim()}
                        >
                            {busy ? (
                                <RefreshCw className="spin" size={17} />
                            ) : (
                                <Play size={17} />
                            )}
                            {busy ? "Scanning..." : "Start Scan"}
                        </button>
                    </div>

                    <div className="connection-status">
                        <span
                            className={`status-dot ${connectionStatus === "connected"
                                ? "connected"
                                : connectionStatus === "failed"
                                    ? "failed"
                                    : ""
                                }`}
                        />

                        AWS connection: {connectionStatus}
                    </div>

                    {scan && (
                        <div className="last-scan">
                            <Activity size={17} />
                            Last scan: {scan.created_at}
                            <span>{scan.scan_status}</span>
                        </div>
                    )}
                </section>
            )}

            {activePage === "settings" && (
                <section className="panel">
                    <span className="eyebrow">CONFIGURATION</span>
                    <h2>Application Settings</h2>
                    <p>
                        Backend URL is configured through the frontend
                        environment variable VITE_API_BASE_URL.
                    </p>
                    <p>
                        AWS credentials are managed by the backend AWS
                        credential provider chain, not by this page.
                    </p>
                </section>
            )}

            <FindingDetails
                finding={selectedFinding}
                onClose={() => setSelectedFinding(null)}
            />
        </div>
    );
}


function FindingFilters({
    searchTerm,
    setSearchTerm,
    severityFilter,
    setSeverityFilter,
}) {
    return (
        <div className="finding-filters">
            <div className="search-box">
                <Search size={17} />

                <input
                    value={searchTerm}
                    onChange={(event) => setSearchTerm(event.target.value)}
                    placeholder="Search findings or resources..."
                />
            </div>

            <select
                value={severityFilter}
                onChange={(event) => setSeverityFilter(event.target.value)}
            >
                <option value="all">All Severities</option>
                <option value="critical">Critical</option>
                <option value="high">High</option>
                <option value="medium">Medium</option>
                <option value="low">Low</option>
                <option value="informational">Informational</option>
            </select>
        </div>
    );
}