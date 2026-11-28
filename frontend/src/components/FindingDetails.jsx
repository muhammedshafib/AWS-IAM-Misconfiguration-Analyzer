import { X, ShieldAlert, Lightbulb, FileSearch } from "lucide-react";

export default function FindingDetails({ finding, onClose }) {
    if (!finding) return null;

    return (
        <div className="drawer-backdrop" onClick={onClose}>
            <aside
                className="details-drawer"
                onClick={(event) => event.stopPropagation()}
            >
                <div className="drawer-header">
                    <div>
                        <span className="eyebrow">FINDING DETAILS</span>
                        <h2>Security Finding</h2>
                    </div>

                    <button
                        className="icon-button"
                        onClick={onClose}
                        aria-label="Close finding details"
                    >
                        <X size={19} />
                    </button>
                </div>

                <div className="drawer-content">
                    <span className={`severity ${finding.severity}`}>
                        {finding.severity}
                    </span>

                    <h2 className="drawer-title">{finding.title}</h2>

                    <p className="drawer-description">
                        {finding.description}
                    </p>

                    <div className="detail-block">
                        <h3>
                            <ShieldAlert size={17} /> Resource information
                        </h3>

                        <div className="detail-line">
                            <span>Resource</span>
                            <strong>{finding.resource_name}</strong>
                        </div>

                        <div className="detail-line">
                            <span>Resource type</span>
                            <strong>{finding.resource_type}</strong>
                        </div>

                        <div className="detail-line">
                            <span>Resource ARN</span>
                            <strong className="break-text">
                                {finding.resource_arn || "Not available"}
                            </strong>
                        </div>

                        <div className="detail-line">
                            <span>Finding ID</span>
                            <strong>{finding.finding_id}</strong>
                        </div>
                    </div>

                    <div className="detail-block">
                        <h3>
                            <FileSearch size={17} /> Evidence
                        </h3>

                        <pre className="evidence-code">
                            {JSON.stringify(finding.evidence || {}, null, 2)}
                        </pre>
                    </div>

                    <div className="recommendation-block">
                        <h3>
                            <Lightbulb size={17} /> Recommended remediation
                        </h3>

                        <p>{finding.recommendation}</p>
                    </div>
                </div>
            </aside>
        </div>
    );
}