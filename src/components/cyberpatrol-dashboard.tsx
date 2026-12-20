import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  BookOpenCheck,
  ChevronDown,
  CircleDot,
  ClipboardList,
  Clock3,
  Command,
  Database,
  FileCog,
  FileSearch2,
  FileStack,
  FileText,
  Fingerprint,
  Gauge,
  Globe2,
  HardDriveDownload,
  LayoutDashboard,
  LockKeyhole,
  Network,
  Radio,
  Search,
  Settings2,
  Shield,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  UserRound,
  Waypoints,
  type LucideIcon,
} from "lucide-react";
import { authorizedRequest, configErrorMessage, localApiBaseUrl } from "@/lib/auth-client";
import type { OfficerSession } from "@/lib/auth-client";

type Section = {
  label: string;
  icon: LucideIcon;
  group: "Workspace" | "Operations" | "Administration";
};

type ApiHealth = {
  status: string;
  database: string;
  ollama: string;
  ollama_url: string;
};

type ApiState =
  | { phase: "checking" }
  | { phase: "offline" }
  | { phase: "online"; health: ApiHealth };

const sections: Section[] = [
  { label: "Dashboard", icon: LayoutDashboard, group: "Workspace" },
  { label: "Ingest NCRP", icon: FileStack, group: "Workspace" },
  { label: "Indicators & Correlation", icon: Fingerprint, group: "Workspace" },
  { label: "Live Web/Domain Scan", icon: Globe2, group: "Operations" },
  { label: "Risk & Verification Queue", icon: ShieldAlert, group: "Operations" },
  { label: "Infrastructure Graph", icon: Waypoints, group: "Operations" },
  { label: "Notices & Exports", icon: FileText, group: "Operations" },
  { label: "Periodic Monitoring", icon: Radio, group: "Operations" },
  { label: "Config/Rules", icon: FileCog, group: "Administration" },
  { label: "Audit Logs", icon: ClipboardList, group: "Administration" },
];

const sectionCopy: Record<string, { eyebrow: string; description: string }> = {
  "Ingest NCRP": {
    eyebrow: "CASE INTAKE",
    description: "The local workspace for preparing NCRP complaint imports and their source records.",
  },
  "Indicators & Correlation": {
    eyebrow: "INTELLIGENCE",
    description: "Review identifiers from complaints and correlate them against authorized local sources.",
  },
  "Live Web/Domain Scan": {
    eyebrow: "DOMAIN INTELLIGENCE",
    description: "A workspace for recording and reviewing web and domain assessment activity.",
  },
  "Risk & Verification Queue": {
    eyebrow: "HUMAN REVIEW",
    description: "Analyst verification remains an accountable step before any recommended action.",
  },
  "Infrastructure Graph": {
    eyebrow: "RELATIONSHIP ANALYSIS",
    description: "Organize related indicators and infrastructure after local records are available.",
  },
  "Notices & Exports": {
    eyebrow: "CONTROLLED OUTPUT",
    description: "Locally prepared notices and exports stay under the installation's access controls.",
  },
  "Periodic Monitoring": {
    eyebrow: "CHANGE DETECTION",
    description: "Monitor locally approved indicators over time when a monitoring schedule is configured.",
  },
  "Audit Logs": {
    eyebrow: "ACCOUNTABILITY",
    description: "Append-only records of authorized activity in the local installation.",
  },
};

const configurationFiles = [
  {
    id: "fraud-categories",
    filename: "fraud_categories.json",
    title: "Fraud categories",
    description: "Website and fraud classifications",
    icon: FileSearch2,
    accent: "accent-teal",
  },
  {
    id: "risk-rules",
    filename: "risk_scoring_rules.json",
    title: "Risk scoring rules",
    description: "Dimension weights and review thresholds",
    icon: Gauge,
    accent: "accent-blue",
  },
  {
    id: "payment-indicators",
    filename: "payment_indicators.json",
    title: "Payment indicators",
    description: "Payment channels and configurable red flags",
    icon: Database,
    accent: "accent-amber",
  },
  {
    id: "blacklist-sources",
    filename: "blacklist_sources.json",
    title: "Intelligence sources",
    description: "Local and explicitly authorized sources",
    icon: Network,
    accent: "accent-violet",
  },
];

function isApiHealth(value: unknown): value is ApiHealth {
  if (typeof value !== "object" || value === null) return false;
  return (
    "status" in value &&
    typeof value.status === "string" &&
    "database" in value &&
    typeof value.database === "string" &&
    "ollama" in value &&
    typeof value.ollama === "string" &&
    "ollama_url" in value &&
    typeof value.ollama_url === "string"
  );
}

function useLocalApiHealth(): ApiState {
  const [state, setState] = useState<ApiState>({ phase: "checking" });

  useEffect(() => {
    const controller = new AbortController();
    const baseUrl = localApiBaseUrl();

    fetch(`${baseUrl}/api/health`, { signal: controller.signal })
      .then(async (response) => {
        if (!response.ok) throw new Error("Local API is not available");
        const payload: unknown = await response.json();
        if (!isApiHealth(payload)) throw new Error("Local API health response is incomplete");
        setState({ phase: "online", health: payload });
      })
      .catch(() => {
        if (!controller.signal.aborted) setState({ phase: "offline" });
      });

    return () => controller.abort();
  }, []);

  return state;
}

function StatusDot({ tone = "online" }: { tone?: "online" | "warn" | "offline" }) {
  return <span aria-hidden="true" className={`status-dot status-dot-${tone}`} />;
}

function NavigationButton({
  item,
  active,
  onClick,
}: {
  item: Section;
  active: boolean;
  onClick: () => void;
}) {
  const Icon = item.icon;
  return (
    <button
      type="button"
      aria-current={active ? "page" : undefined}
      className={`nav-item${active ? " nav-item-active" : ""}`}
      onClick={onClick}
    >
      <Icon aria-hidden="true" className="nav-item-icon" size={17} strokeWidth={1.8} />
      <span>{item.label}</span>
      {active ? <span className="nav-current-mark" /> : null}
    </button>
  );
}

function SectionHeading({ section }: { section: string }) {
  if (section === "Dashboard") {
    return (
      <div className="section-heading">
        <p className="eyebrow">OPERATIONS OVERVIEW</p>
        <div className="title-line">
          <h1>Good morning, officer</h1>
          <span className="local-chip"><CircleDot size={11} /> LOCAL-FIRST MODE</span>
        </div>
        <p className="page-description">A clear view of your cyber patrolling workspace and local services.</p>
      </div>
    );
  }

  if (section === "Config/Rules") {
    return (
      <div className="section-heading">
        <p className="eyebrow">ADMINISTRATION / CONFIGURATION</p>
        <div className="title-line"><h1>Rules &amp; configuration</h1><span className="local-chip"><LockKeyhole size={12} /> ADMIN CONTROLLED</span></div>
        <p className="page-description">Rule files are read from your local <code>./config/</code> folder. No fraud rules are embedded in the interface.</p>
      </div>
    );
  }

  const content = sectionCopy[section] ?? {
    eyebrow: "CYBERPATROL WORKSPACE",
    description: "A local workspace for authorized cybercrime intelligence operations.",
  };

  return (
    <div className="section-heading">
      <p className="eyebrow">{content.eyebrow}</p>
      <div className="title-line"><h1>{section}</h1><span className="local-chip"><LockKeyhole size={12} /> AUTHORIZED USE</span></div>
      <p className="page-description">{content.description}</p>
    </div>
  );
}

function DashboardOverview({ api }: { api: ApiState }) {
  const serviceLabel = api.phase === "online"
    ? "Local services reachable"
    : api.phase === "checking"
      ? "Checking local services"
      : "Local API not connected";
  const serviceTone = api.phase === "online" ? "online" : api.phase === "checking" ? "warn" : "offline";

  return (
    <>
      <section className={`service-banner service-banner-${serviceTone}`} aria-label="Local service status">
        <div className="service-banner-icon">
          {api.phase === "online" ? <ShieldCheck size={20} /> : <AlertTriangle size={20} />}
        </div>
        <div className="service-banner-copy">
          <strong>{serviceLabel}</strong>
          <span>
            {api.phase === "online"
              ? `Database ${api.health.database}. Ollama ${api.health.ollama}. Your app is using its local API.`
              : api.phase === "checking"
                ? "Checking the local FastAPI service at 127.0.0.1:8000. No case data is being shown."
                : "Start the local FastAPI service to connect this interface. This preview contains no case or intelligence records."}
          </span>
        </div>
        <span className={`service-banner-status service-banner-status-${serviceTone}`}><StatusDot tone={serviceTone} />{api.phase === "online" ? "CONNECTED" : api.phase === "checking" ? "CHECKING" : "OFFLINE"}</span>
      </section>

      <section className="metrics-grid" aria-label="Local workspace summary">
        <article className="metric-card">
          <div className="metric-card-top"><span>CASE FILES</span><span className="metric-icon"><FileStack size={17} /></span></div>
          <div className="metric-value">—</div>
          <div className="metric-meta"><span className="metric-note">Awaiting local records</span><span className="metric-meta-icon"><Activity size={14} /></span></div>
        </article>
        <article className="metric-card">
          <div className="metric-card-top"><span>INDICATORS</span><span className="metric-icon"><Fingerprint size={17} /></span></div>
          <div className="metric-value">—</div>
          <div className="metric-meta"><span className="metric-note">Awaiting local records</span><span className="metric-meta-icon"><Waypoints size={14} /></span></div>
        </article>
        <article className="metric-card">
          <div className="metric-card-top"><span>REVIEW QUEUE</span><span className="metric-icon metric-icon-amber"><ShieldAlert size={17} /></span></div>
          <div className="metric-value">—</div>
          <div className="metric-meta"><span className="metric-note">Human review remains essential</span><span className="metric-meta-icon"><UserRound size={14} /></span></div>
        </article>
        <article className="metric-card">
          <div className="metric-card-top"><span>MONITORED DOMAINS</span><span className="metric-icon metric-icon-blue"><Globe2 size={17} /></span></div>
          <div className="metric-value">—</div>
          <div className="metric-meta"><span className="metric-note">Local monitoring only</span><span className="metric-meta-icon"><Radio size={14} /></span></div>
        </article>
      </section>

      <section className="overview-grid">
        <article className="panel intelligence-panel">
          <div className="panel-heading">
            <div>
              <p className="panel-kicker">CASEWORK ACTIVITY</p>
              <h2>Local intelligence overview</h2>
            </div>
            <span className="subtle-outline-chip"><Database size={13} /> DATABASE LINK REQUIRED</span>
          </div>
          <div className="activity-empty-chart">
            <div className="chart-axis-labels"><span>REVIEWED</span><span>INGESTED</span></div>
            <svg className="empty-chart-lines" viewBox="0 0 640 180" role="img" aria-label="No local case activity available yet">
              <defs>
                <linearGradient id="chartFade" x1="0" x2="0" y1="0" y2="1">
                  <stop offset="0%" stopColor="currentColor" stopOpacity="0.16" />
                  <stop offset="100%" stopColor="currentColor" stopOpacity="0" />
                </linearGradient>
              </defs>
              <path className="chart-gridline" d="M0 35H640M0 80H640M0 125H640M0 170H640" />
              <path className="chart-dash" d="M0 103H640" />
              <circle className="chart-endpoint" cx="624" cy="103" r="4" />
              <path className="chart-area" d="M0 103H640V178H0Z" />
            </svg>
            <div className="chart-empty-copy"><span className="chart-empty-icon"><Clock3 size={18} /></span><strong>Nothing to plot yet</strong><span>Local activity appears here after records are added to this installation.</span></div>
          </div>
          <div className="chart-footer"><span><i className="legend-dot legend-dot-teal" /> Local case activity</span><span>NO RECORDS LOADED</span></div>
        </article>

        <article className="panel pulse-panel">
          <div className="panel-heading">
            <div><p className="panel-kicker">SERVICE PULSE</p><h2>Local environment</h2></div>
            <span className="pulse-orbit"><span><Activity size={20} /></span></span>
          </div>
          <div className="service-list">
            <div className="service-row"><span className="service-row-icon"><Database size={15} /></span><div><strong>Local database</strong><small>Application records</small></div><span className="service-row-value"><StatusDot tone={api.phase === "online" && api.health.database === "connected" ? "online" : "warn"} />{api.phase === "online" ? api.health.database : "Waiting"}</span></div>
            <div className="service-row"><span className="service-row-icon"><Sparkles size={15} /></span><div><strong>Ollama</strong><small>Optional local AI service</small></div><span className="service-row-value"><StatusDot tone={api.phase === "online" && api.health.ollama === "reachable" ? "online" : "warn"} />{api.phase === "online" ? api.health.ollama : "Not checked"}</span></div>
            <div className="service-row"><span className="service-row-icon"><HardDriveDownload size={15} /></span><div><strong>Evidence storage</strong><small>Private local folders</small></div><span className="service-row-value"><StatusDot tone="online" />Local</span></div>
          </div>
          <div className="privacy-footnote"><ShieldCheck size={15} /><span>Evidence stays outside the public web folder.</span></div>
        </article>
      </section>

      <section className="overview-grid overview-grid-bottom">
        <article className="panel queue-panel">
          <div className="panel-heading">
            <div><p className="panel-kicker">HUMAN REVIEW</p><h2>Verification workspace</h2></div>
            <span className="queue-icon"><BookOpenCheck size={18} /></span>
          </div>
          <div className="queue-empty"><div className="queue-empty-symbol"><ShieldCheck size={21} /></div><div><strong>No verified case records in this preview</strong><span>Assessment and verification data will be read from your protected local database.</span></div></div>
          <div className="queue-footer"><span><StatusDot tone="warn" /> Review starts with case evidence</span><span>NO ACTIONS PENDING</span></div>
        </article>
        <article className="panel architecture-panel">
          <div className="architecture-graphic" aria-hidden="true">
            <span className="architecture-line line-one" /><span className="architecture-line line-two" /><span className="architecture-line line-three" />
            <span className="architecture-node node-one"><Shield size={14} /></span><span className="architecture-node node-two"><Database size={13} /></span><span className="architecture-node node-three"><LockKeyhole size={13} /></span><span className="architecture-node node-four"><FileCog size={13} /></span>
          </div>
          <div className="architecture-copy"><p className="panel-kicker">BUILT FOR LOCAL CONTROL</p><h2>Evidence. Rules. Accountability.</h2><p>Case artifacts, intelligence criteria, and access records stay within your configured installation.</p><span className="architecture-link">LOCAL-FIRST BY DESIGN <ShieldCheck size={13} /></span></div>
        </article>
      </section>
    </>
  );
}

function ConfigurationOverview({ api, onGoToAudit, accessToken }: { api: ApiState; onGoToAudit: () => void; accessToken: string }) {
  const isConnected = api.phase === "online";
  const [selectedConfigId, setSelectedConfigId] = useState<string | null>(null);
  const [editorText, setEditorText] = useState("");
  const [statusMessage, setStatusMessage] = useState("");
  const [errorMessage, setErrorMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const selectedConfig = configurationFiles.find((file) => file.id === selectedConfigId) ?? null;

  async function openConfiguration(configId: string) {
    setSelectedConfigId(configId);
    setEditorText("");
    setStatusMessage("");
    setErrorMessage("");
    setIsLoading(true);
    try {
      const response = await authorizedRequest(accessToken, `/api/config/${configId}`);
      const payload: unknown = await response.json().catch(() => null);
      if (!response.ok) throw new Error(configErrorMessage(payload, "Local configuration could not be loaded."));
      setEditorText(JSON.stringify(payload, null, 2));
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : "Local configuration could not be loaded.");
    } finally {
      setIsLoading(false);
    }
  }

  async function saveConfiguration() {
    if (selectedConfig === null) return;
    setStatusMessage("");
    setErrorMessage("");
    setIsSaving(true);
    try {
      const payload: unknown = JSON.parse(editorText);
      if (typeof payload !== "object" || payload === null || Array.isArray(payload)) {
        throw new Error("Configuration must be a JSON object.");
      }
      const response = await authorizedRequest(accessToken, `/api/config/${selectedConfig.id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const result: unknown = await response.json().catch(() => null);
      if (!response.ok) throw new Error(configErrorMessage(result, "The local configuration could not be saved."));
      setEditorText(JSON.stringify(result, null, 2));
      setStatusMessage("Saved on this installation and recorded in the audit log.");
    } catch (error) {
      setErrorMessage(error instanceof SyntaxError ? "Check the JSON syntax before saving." : error instanceof Error ? error.message : "The local configuration could not be saved.");
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <>
      <section className={`service-banner ${isConnected ? "service-banner-online" : "service-banner-offline"}`}>
        <div className="service-banner-icon">{isConnected ? <ShieldCheck size={20} /> : <LockKeyhole size={20} />}</div>
        <div className="service-banner-copy"><strong>{isConnected ? "Local configuration service connected" : "Configuration files stay local"}</strong><span>{isConnected ? "Administrator sign-in is required before rules can be viewed or changed." : "Connect the protected local API and sign in as an administrator to manage the JSON rule files."}</span></div>
        <span className="service-banner-status"><StatusDot tone={isConnected ? "online" : "warn"} />{isConnected ? "ADMIN ONLY" : "LOCAL FILES"}</span>
      </section>

      <section className="configuration-grid" aria-label="Editable local configuration files">
        {configurationFiles.map((file) => {
          const Icon = file.icon;
          return (
            <article key={file.filename} className="panel config-file-card">
              <div className={`config-file-icon ${file.accent}`}><Icon size={19} /></div>
              <div className="config-file-heading"><h2>{file.title}</h2><span className="config-protected"><LockKeyhole size={11} /> PROTECTED</span></div>
              <p>{file.description}</p>
              <div className="config-file-path"><span>./config/</span><strong>{file.filename}</strong></div>
              <button type="button" className="config-file-footer config-file-open" aria-label={`Edit ${file.title}`} onClick={() => openConfiguration(file.id)}><span><span className="config-status-dot" /> Configurable JSON</span><span>Edit JSON <ArrowRight size={15} /></span></button>
            </article>
          );
        })}
      </section>

      {selectedConfig !== null ? (
        <section className="panel config-editor-panel" aria-labelledby="config-editor-heading">
          <div className="config-editor-heading">
            <div><p className="panel-kicker">LOCAL RULE FILE</p><h2 id="config-editor-heading">Edit {selectedConfig.title}</h2><p>Changes are validated, saved to <code>./config/{selectedConfig.filename}</code>, and added to the audit log.</p></div>
            <button type="button" className="config-close-button" aria-label="Close configuration editor" onClick={() => { setSelectedConfigId(null); setStatusMessage(""); setErrorMessage(""); }}>Close</button>
          </div>
          <label className="config-editor-label" htmlFor="local-rule-json">JSON configuration</label>
          <textarea id="local-rule-json" className="config-json-editor" aria-label={`Edit ${selectedConfig.title} JSON configuration`} value={editorText} onChange={(event) => { setEditorText(event.target.value); setStatusMessage(""); setErrorMessage(""); }} spellCheck={false} rows={16} disabled={isLoading || isSaving} />
          {isLoading ? <p className="config-editor-status" role="status">Loading the protected local file…</p> : null}
          {statusMessage ? <p className="config-editor-status config-editor-success" role="status">{statusMessage}</p> : null}
          {errorMessage ? <p className="config-editor-error" role="alert">{errorMessage}</p> : null}
          <div className="config-editor-actions"><span>Administrator access only · Local installation</span><button type="button" className="config-save-button" onClick={() => void saveConfiguration()} disabled={isLoading || isSaving || editorText.length === 0}>{isSaving ? "Saving…" : "Save configuration"} <ArrowRight size={15} /></button></div>
        </section>
      ) : null}

      <section className="configuration-lower-grid">
        <article className="panel configuration-policy">
          <div className="panel-heading"><div><p className="panel-kicker">GOVERNANCE</p><h2>Local rule controls</h2></div><span className="policy-heading-icon"><Settings2 size={17} /></span></div>
          <div className="policy-row"><span className="policy-check"><ShieldCheck size={14} /></span><span><strong>Configuration remains on this installation</strong><small>The API reads and writes JSON files in <code>./config/</code>.</small></span></div>
          <div className="policy-row"><span className="policy-check"><LockKeyhole size={14} /></span><span><strong>Rule changes require an administrator</strong><small>Every rule edit is recorded in the protected audit log.</small></span></div>
          <div className="policy-row"><span className="policy-check"><BookOpenCheck size={14} /></span><span><strong>Review decisions remain human-led</strong><small>Configuration does not replace officer verification.</small></span></div>
        </article>
        <article className="panel quick-links-panel">
          <p className="panel-kicker">CONTROLLED OPERATIONS</p><h2>Keep changes accountable</h2><p>Configuration edits and deletions should be reviewed alongside local audit entries.</p>
          <button type="button" className="inline-link-button" onClick={onGoToAudit}>Open audit logs <ArrowRight size={15} /></button>
        </article>
      </section>
    </>
  );
}

function EmptyWorkspace({ section, onOpenConfig }: { section: string; onOpenConfig: () => void }) {
  const activeSection = sections.find((item) => item.label === section);
  const Icon = activeSection?.icon ?? FileSearch2;

  return (
    <section className="panel empty-workspace-panel">
      <div className="workspace-emblem"><Icon size={25} strokeWidth={1.55} /></div>
      <span className="workspace-state"><StatusDot tone="warn" /> LOCAL DATA NOT CONNECTED</span>
      <h2>This workspace is ready for local records</h2>
      <p>Phase 1 sets up the local database, access controls, protected evidence storage, and configurable rules. No scan or case records are included in this preview.</p>
      <button type="button" className="workspace-action" onClick={onOpenConfig}>Review local configuration <ArrowRight size={16} /></button>
      <div className="workspace-footnote"><LockKeyhole size={13} /> Private records are not loaded into this dashboard.</div>
    </section>
  );
}

export function CyberPatrolDashboard({ accessToken, user, onSignOut }: { accessToken: string; user: OfficerSession; onSignOut: () => void }) {
  const api = useLocalApiHealth();
  const [activeSection, setActiveSection] = useState("Dashboard");
  const [sectionSearch, setSectionSearch] = useState("");
  const availableSections = user.role === "admin" ? sections : sections.filter((section) => section.group !== "Administration");
  const filteredSections = useMemo(() => {
    const query = sectionSearch.trim().toLowerCase();
    return query ? availableSections.filter((section) => section.label.toLowerCase().includes(query)) : availableSections;
  }, [availableSections, sectionSearch]);

  const content = activeSection === "Dashboard"
    ? <DashboardOverview api={api} />
    : activeSection === "Config/Rules"
      ? <ConfigurationOverview api={api} accessToken={accessToken} onGoToAudit={() => setActiveSection("Audit Logs")} />
      : <EmptyWorkspace section={activeSection} onOpenConfig={() => setActiveSection("Config/Rules")} />;

  return (
    <div className="app-shell">
      <a className="skip-link" href="#workspace-main">Skip to workspace</a>
      <aside className="sidebar">
        <div className="brand-lockup">
          <span className="brand-symbol"><ShieldCheck size={22} strokeWidth={1.8} /></span>
          <span className="brand-type"><strong>CyberPatrol<span> AI</span></strong><small>CYBER CRIME WING</small></span>
        </div>

        <div className="deployment-card">
          <span className="deployment-orbit"><span /></span>
          <div><strong>LOCAL INSTALLATION</strong><small>Private workspace</small></div>
          <span className="deployment-indicator" aria-label="Local deployment"><StatusDot /></span>
        </div>

        <label className="nav-search">
          <Search size={15} aria-hidden="true" />
          <input aria-label="Filter workspace sections" value={sectionSearch} onChange={(event) => setSectionSearch(event.target.value)} placeholder="Find a workspace" />
          <span className="search-shortcut"><Command size={10} /> K</span>
        </label>

        <nav className="sidebar-nav" aria-label="CyberPatrol sections">
          {(["Workspace", "Operations", "Administration"] as const).map((group) => {
            const groupItems = filteredSections.filter((section) => section.group === group);
            if (groupItems.length === 0) return null;
            return (
              <div key={group} className="nav-group">
                <p className="nav-group-label">{group}</p>
                <div className="nav-group-items">{groupItems.map((item) => <NavigationButton key={item.label} item={item} active={activeSection === item.label} onClick={() => setActiveSection(item.label)} />)}</div>
              </div>
            );
          })}
          {filteredSections.length === 0 ? <p className="nav-no-results">No matching sections.</p> : null}
        </nav>

        <div className="sidebar-spacer" />
        <div className="offline-notice"><div className="offline-notice-icon"><LockKeyhole size={15} /></div><div><strong>Local-first by design</strong><span>No external intelligence feed is enabled by default.</span></div></div>
        <div className="officer-button"><span className="officer-avatar"><UserRound size={17} /></span><span className="officer-details"><strong>{user.profile.display_name}</strong><small>{user.role === "admin" ? "Administrator" : "Analyst"} · Local account</small></span></div>
        <div className="sidebar-version"><span>PHASE 1 FOUNDATION</span><span>·</span><span>LOCAL DEPLOYMENT</span></div>
      </aside>

      <main id="workspace-main" className="main-area">
        <header className="topbar">
          <div className="breadcrumb-line"><span>CyberPatrol</span><span className="breadcrumb-slash">/</span><strong>{activeSection}</strong></div>
          <div className="topbar-actions">
            <span className="topbar-local-state"><StatusDot tone={api.phase === "online" ? "online" : "warn"} />{api.phase === "online" ? "LOCAL API CONNECTED" : "LOCAL MODE"}</span>
            <span className="topbar-divider" />
            <button type="button" className="topbar-icon-button" aria-label="Infrastructure status"><Activity size={17} /></button>
            <button type="button" className="profile-menu-button" onClick={onSignOut} aria-label="Sign out of the local account"><span className="profile-avatar"><UserRound size={15} /></span><span>{user.profile.display_name}</span><span className="sign-out-label">SIGN OUT</span></button>
          </div>
        </header>

        <div className="workspace-content">
          <SectionHeading section={activeSection} />
          {content}
          <footer className="workspace-footer"><span><ShieldCheck size={14} /> CYBERPATROL AI · LOCAL-FIRST OPERATIONS</span><span>CASE EVIDENCE AND DECISIONS REMAIN UNDER OFFICER CONTROL</span></footer>
        </div>
      </main>
    </div>
  );
}
