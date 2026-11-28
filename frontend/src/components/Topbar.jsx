import { Bell, ShieldCheck } from "lucide-react";

export default function Topbar({ title, scanStatus }) {
    return (
        <header className="topbar">
            <div>
                <div className="breadcrumb">
                    Security Center / <strong>{title}</strong>
                </div>
                <h1>{title}</h1>
            </div>

            <div className="topbar-actions">
                <div className="system-status">
                    <span className="status-dot" />
                    {scanStatus || "Ready"}
                </div>

                <button className="icon-button" aria-label="Notifications">
                    <Bell size={19} />
                </button>

                <div className="profile-avatar">
                    <ShieldCheck size={19} />
                </div>
            </div>
        </header>
    );
}