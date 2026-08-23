import React, { useEffect, useMemo, useState } from 'react';
import { createRoot } from 'react-dom/client';
import Papa from 'papaparse';
import {
  Activity,
  ArrowDownRight,
  ArrowUpRight,
  BarChart3,
  ChevronRight,
  CircleHelp,
  Clock3,
  Gauge,
  GitBranch,
  Info,
  Layers3,
  Map as MapIcon,
  Menu,
  Network,
  Route,
  Search,
  ShieldAlert,
  SlidersHorizontal,
  Target,
  TimerReset,
  TrendingDown,
  X,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import './styles.css';

const DATA = '/data/';

const readJson = async (name) => fetch(`${DATA}${name}`).then((r) => r.json());
const readCsv = async (name) =>
  new Promise((resolve, reject) => {
    Papa.parse(`${DATA}${name}`, {
      download: true,
      header: true,
      dynamicTyping: true,
      skipEmptyLines: true,
      complete: (result) => resolve(result.data),
      error: reject,
    });
  });

const fmt = (value, digits = 1) =>
  Number.isFinite(Number(value))
    ? Number(value).toLocaleString('en-US', { maximumFractionDigits: digits, minimumFractionDigits: digits })
    : '—';
const pct = (value, digits = 1) => `${fmt(Number(value) * 100, digits)}%`;
const compact = (value) =>
  Number(value).toLocaleString('en-US', { notation: 'compact', maximumFractionDigits: 1 });
const safe = (value) => (value == null || value === '' ? '—' : value);
const friendlyFacility = (value) => {
  const match = String(value || '').match(/^IND(\d{6})([A-Z]{3})/);
  return match ? `Facility ${match[1]} - ${match[2]}` : `Facility ${safe(value)}`;
};
const friendlyCorridor = (source, destination) => `${friendlyFacility(source)} → ${friendlyFacility(destination)}`;
const brokerageLabel = (value) => {
  const numeric = Number(value);
  if (!Number.isFinite(numeric)) return 'Unavailable';
  if (numeric >= 0.01) return 'High';
  if (numeric >= 0.001) return 'Moderate';
  return 'Low';
};

function App() {
  const [page, setPage] = useState('eta');
  const [data, setData] = useState(null);
  const [selectedHub, setSelectedHub] = useState('IND421302AAG');
  const [selectedCorridor, setSelectedCorridor] = useState('IND000000ACB -> IND562132AAA');
  const [selectedEta, setSelectedEta] = useState(null);
  const [mobileNav, setMobileNav] = useState(false);

  useEffect(() => {
    Promise.all([
      readJson('osrm_baseline_metrics.json'),
      readJson('catboost_metrics.json'),
      readJson('graph_model_metrics.json'),
      readJson('node2vec_model_metrics.json'),
      readJson('graphsage_model_metrics.json'),
      readJson('graph_statistics.json'),
      readJson('phase10_metadata.json'),
      readCsv('hub_rankings.csv'),
      readCsv('corridor_rankings_priority.csv'),
      readCsv('intervention_scenarios.csv'),
      readCsv('top_three_interventions.csv'),
      readCsv('route_type_uncertainty.csv'),
      readCsv('route_type_decision_framework.csv'),
      readCsv('graph_nodes_full.csv'),
      readCsv('graph_edges_training_history.csv'),
      readCsv('graphsage_test_predictions.csv'),
      readCsv('catboost_test_predictions.csv'),
      readCsv('canonical_od_leg_modeling.csv'),
    ])
      .then(
        ([
          osrm,
          catboost,
          graph,
          node2vec,
          graphsage,
          graphStats,
          routeMeta,
          hubs,
          corridors,
          scenarios,
          topThree,
          routeUncertainty,
          routeFramework,
          nodes,
          edges,
          graphsagePredictions,
          catboostPredictions,
          modeling,
        ]) => {
          const graphsageMap = new Map(graphsagePredictions.map((r) => [r.od_leg_id, r]));
          const catboostMap = new Map(catboostPredictions.map((r) => [r.od_leg_id, r]));
          const etaRows = modeling
            .filter((r) => r.split === 'test')
            .map((row) => ({
              ...row,
              graphsagePrediction: graphsageMap.get(row.od_leg_id)?.prediction,
              catboostPrediction: catboostMap.get(row.od_leg_id)?.prediction,
            }))
            .filter((row) => Number.isFinite(Number(row.graphsagePrediction)) && Number.isFinite(Number(row.catboostPrediction)));
          const initialEta = etaRows.find((row) =>
            row.source_center === 'IND421302AAF' &&
            row.destination_center === 'IND421302AAR',
          ) || etaRows[0];
          setData({
            osrm,
            catboost,
            graph,
            node2vec,
            graphsage,
            graphStats,
            routeMeta,
            hubs,
            corridors,
            scenarios,
            topThree,
            routeUncertainty,
            routeFramework,
            nodes,
            edges,
            etaRows,
          });
          setSelectedEta(initialEta || null);
        },
      )
      .catch((error) => setData({ error: error.message }));
  }, []);

  const navItems = [
    { id: 'eta', label: 'Explore ETA', icon: Clock3 },
    { id: 'network', label: 'Network', icon: Network },
    { id: 'bottlenecks', label: 'Bottlenecks', icon: ShieldAlert },
    { id: 'intervention', label: 'Interventions', icon: SlidersHorizontal },
    { id: 'overview', label: 'Project overview', icon: Gauge },
    { id: 'methodology', label: 'Project / methodology', icon: Layers3 },
  ];

  if (!data) return <LoadingScreen />;
  if (data.error) return <ErrorScreen message={data.error} />;

  const props = { data, setPage, selectedHub, setSelectedHub, selectedCorridor, setSelectedCorridor, selectedEta, setSelectedEta };

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileNav ? 'sidebar-open' : ''}`}>
        <div className="brand-lockup">
          <div className="brand-mark"><GitBranch size={18} strokeWidth={2.3} /></div>
          <div>
            <div className="brand-name">Network-Aware ETA</div>
            <div className="brand-subtitle">ETA and network intelligence</div>
          </div>
          <button className="icon-button mobile-close" onClick={() => setMobileNav(false)} aria-label="Close navigation"><X size={18} /></button>
        </div>
        <div className="workspace-label">Operations workspace</div>
        <nav>
          {navItems.map(({ id, label, icon: Icon }) => (
            <button key={id} className={`nav-item ${page === id ? 'active' : ''}`} onClick={() => { setPage(id); setMobileNav(false); }}>
              <Icon size={18} />
              <span>{label}</span>
              {page === id && <ChevronRight className="nav-arrow" size={16} />}
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="status-line"><span className="status-dot" /> Operations workspace</div>
          <div className="sidebar-note">Network-aware ETA and operations intelligence</div>
        </div>
      </aside>
      <main className="main-content">
        <header className="topbar">
          <button className="icon-button mobile-menu" onClick={() => setMobileNav(true)} aria-label="Open navigation"><Menu size={20} /></button>
          <div>
            <h1>{navItems.find((item) => item.id === page)?.label}</h1>
          </div>
          <div className="topbar-meta">
            <span className="data-badge"><span className="status-dot" /> Decision support</span>
          </div>
        </header>
        <div className="page-container">
          {page === 'overview' && <Overview {...props} />}
          {page === 'eta' && <EtaIntelligence {...props} />}
          {page === 'network' && <NetworkExplorer {...props} />}
          {page === 'bottlenecks' && <Bottlenecks {...props} />}
          {page === 'intervention' && <Intervention {...props} />}
          {page === 'methodology' && <Methodology {...props} />}
        </div>
      </main>
    </div>
  );
}

function LoadingScreen() {
  return <div className="loading-screen"><div className="loading-mark"><Activity size={22} /></div><strong>Loading validated outputs</strong><span>Preparing the network intelligence workspace…</span></div>;
}

function ErrorScreen({ message }) {
  return <div className="loading-screen"><div className="loading-mark error"><CircleHelp size={22} /></div><strong>Unable to load project outputs</strong><span>{message}</span></div>;
}

function SectionIntro({ kicker, title, children, action }) {
  return <div className="section-intro"><div><div className="eyebrow">{kicker}</div><h2>{title}</h2>{children && <p>{children}</p>}</div>{action}</div>;
}

function StatTile({ label, value, detail, tone = 'neutral', icon: Icon }) {
  return <div className={`stat-tile ${tone}`}><div className="stat-head"><span>{label}</span>{Icon && <Icon size={17} />}</div><strong>{value}</strong>{detail && <small>{detail}</small>}</div>;
}

function MetricStrip({ data }) {
  const metrics = [
    { label: 'OSRM', mae: data.osrm.metrics.mae, acc: data.osrm.metrics.within_15_percent, tone: 'muted' },
    { label: 'CatBoost', mae: data.catboost.test_metrics.mae, acc: data.catboost.test_metrics.within_15_percent },
    { label: 'Engineered graph', mae: data.graph.summary.catboost_all_graph.test.mae, acc: data.graph.summary.catboost_all_graph.test.within_15_percent },
    { label: 'Node2Vec', mae: data.node2vec.results.catboost_node2vec.test.mae, acc: data.node2vec.results.catboost_node2vec.test.within_15_percent },
    { label: 'GraphSAGE', mae: data.graphsage.results.graphsage.test.mae, acc: data.graphsage.results.graphsage.test.within_15_percent, tone: 'accent' },
  ];
  return <div className="metric-strip">{metrics.map((metric) => <div className={`metric-cell ${metric.tone}`} key={metric.label}><span>{metric.label}</span><strong>{fmt(metric.mae, 2)} <small>min MAE</small></strong><em>{pct(metric.acc, 1)} within 15% of actual</em></div>)}</div>;
}

function Overview({ data, setPage, setSelectedHub, setSelectedCorridor }) {
  const chartData = [
    ['OSRM', data.osrm.metrics.mae],
    ['CatBoost', data.catboost.test_metrics.mae],
    ['Graph features', data.graph.summary.catboost_all_graph.test.mae],
    ['Node2Vec', data.node2vec.results.catboost_node2vec.test.mae],
    ['GraphSAGE', data.graphsage.results.graphsage.test.mae],
  ].map(([name, mae]) => ({ name, mae: Number(mae.toFixed(2)) }));
  return <div className="stack">
    <section className="hero-band">
      <div className="hero-copy">
        <div className="eyebrow">Network intelligence</div>
        <h2>Graph Learning for Network-Aware ETA Prediction</h2>
        <p>Routing gives a physically grounded estimate. The network-aware model adds learned operational context, then the network view shows where excess travel time is concentrated for investigation.</p>
        <div className="hero-actions"><button className="primary-button" onClick={() => setPage('eta')}>Explore a journey <ChevronRight size={17} /></button><button className="text-button" onClick={() => setPage('bottlenecks')}>See operational priorities <ArrowUpRight size={16} /></button></div>
      </div>
      <div className="hero-callout">
        <div className="callout-label">Prediction quality</div>
        <div className="hero-result-row"><span>OSRM MAE</span><strong>107.76 <small>min</small></strong></div>
        <div className="hero-result-row highlight"><span>GraphSAGE MAE</span><strong>35.85 <small>min</small></strong></div>
        <div className="callout-rule"><span>48.201%</span> within 15% of actual</div>
        <small>Network-aware modeling substantially reduces average ETA error compared with routing alone.</small>
      </div>
    </section>
    <MetricStrip data={data} />
    <div className="grid-2">
      <section className="panel chart-panel">
        <SectionIntro kicker="Model progression" title="Prediction error falls as context is added" action={<span className="unit-note">MAE · minutes</span>} />
        <div className="chart-wrap"><ResponsiveContainer width="100%" height={250}><BarChart data={chartData} margin={{ top: 12, right: 10, left: -15, bottom: 0 }}><CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e6e1" /><XAxis dataKey="name" tick={{ fill: '#64706b', fontSize: 12 }} axisLine={false} tickLine={false} /><YAxis tick={{ fill: '#64706b', fontSize: 12 }} axisLine={false} tickLine={false} /><Tooltip formatter={(value) => [`${value} min`, 'MAE']} contentStyle={{ border: '1px solid #dfe4df', borderRadius: 6, boxShadow: '0 8px 20px rgba(31,43,38,.08)' }} /><Bar dataKey="mae" radius={[4, 4, 0, 0]}>{chartData.map((entry, index) => <Cell key={entry.name} fill={index === chartData.length - 1 ? '#c96d3d' : index === 0 ? '#8a9790' : '#3a6b61'} />)}</Bar></BarChart></ResponsiveContainer></div>
      </section>
      <section className="panel story-panel">
        <SectionIntro kicker="What this means operationally" title="Better estimates show how much uncertainty remains." />
        <div className="story-list">
          <StoryRow title="Routing is a useful starting point" copy="OSRM provides a physical travel-time estimate, but observed operations can run materially longer." />
          <StoryRow title="Network context improves the estimate" copy="The progression from CatBoost to GraphSAGE shows the value of adding network behavior to the routing baseline." />
          <StoryRow title="Network analysis points to where to look" copy="Exposure and excess travel-time burden identify investigation priorities; they do not prove a root cause." />
        </div>
      </section>
    </div>
    <section className="panel">
      <SectionIntro kicker="Operational priorities" title="Facilities with the most excess travel-time burden" action={<button className="text-button" onClick={() => setPage('bottlenecks')}>View priorities <ChevronRight size={15} /></button>} />
      <HubTable hubs={data.hubs.slice(0, 5)} onSelect={(hub) => { setSelectedHub(hub.facility); setPage('network'); }} compact />
    </section>
    <section className="panel">
      <SectionIntro kicker="Route focus" title="Routes worth investigating next" action={<button className="text-button" onClick={() => setPage('bottlenecks')}>Open route priorities <ChevronRight size={15} /></button>} />
      <CorridorTable corridors={data.corridors.slice(0, 5)} onSelect={(corridor) => { setSelectedCorridor(`${corridor.source_center} -> ${corridor.destination_center}`); setPage('intervention'); }} />
    </section>
  </div>;
}

function StoryRow({ title, copy }) {
  return <div className="story-row"><div className="story-marker" /><div><strong>{title}</strong><p>{copy}</p></div></div>;
}

function EtaIntelligence({ data, selectedEta, setSelectedEta, setPage, setSelectedHub }) {
  const rows = data.etaRows;
  const defaultRow = rows.find((row) =>
    row.source_center === 'IND421302AAF' &&
    row.destination_center === 'IND421302AAR',
  ) || rows[0];
  const [source, setSource] = useState(defaultRow?.source_center || '');
  const [destination, setDestination] = useState(defaultRow?.destination_center || '');
  const [routeType, setRouteType] = useState(defaultRow?.route_type || 'Carting');
  const [selectionMessage, setSelectionMessage] = useState('');
  const sources = [...new Set(rows.map((row) => row.source_center).filter(Boolean))].sort();
  const routeTypes = [...new Set(rows.map((row) => row.route_type).filter(Boolean))].sort();
  const destinationOptions = [...new Set(rows.filter((row) => row.source_center === source && (!routeType || row.route_type === routeType)).map((row) => row.destination_center).filter(Boolean))].sort();
  const current = selectedEta || rows[0];
  const matchingRow = rows.find((row) => row.source_center === source && row.destination_center === destination && row.route_type === routeType);
  const corridor = data.corridors.find((row) => row.source_center === current?.source_center && row.destination_center === current?.destination_center);
  const sourceHub = data.hubs.find((row) => row.facility === current?.source_center);
  const destinationHub = data.hubs.find((row) => row.facility === current?.destination_center);
  const difference = current ? Number(current.graphsagePrediction) - Number(current.osrm_time) : 0;
  const actualTime = Number(current?.actual_time);
  const osrmTime = Number(current?.osrm_time);
  const graphsageTime = Number(current?.graphsagePrediction);
  const osrmError = actualTime - osrmTime;
  const graphsageError = actualTime - graphsageTime;
  const osrmAbsoluteError = Math.abs(osrmError);
  const graphsageAbsoluteError = Math.abs(graphsageError);
  const errorReduction = osrmAbsoluteError - graphsageAbsoluteError;
  const errorReductionPercent = osrmAbsoluteError ? (errorReduction / osrmAbsoluteError) * 100 : null;
  const closerEstimate = osrmAbsoluteError <= graphsageAbsoluteError ? 'OSRM' : 'Network-aware ETA';
  const closerBy = Math.abs(osrmAbsoluteError - graphsageAbsoluteError);

  useEffect(() => {
    if (!source || !routeType) return;
    const firstDestination = rows.find((row) => row.source_center === source && row.route_type === routeType)?.destination_center;
    if (firstDestination && !destinationOptions.includes(destination)) setDestination(firstDestination);
  }, [source, routeType, destinationOptions.join('|')]);

  const explore = () => {
    if (!matchingRow) {
      setSelectionMessage('Prediction unavailable for this facility combination with the available model evidence.');
      return;
    }
    setSelectionMessage('');
    setSelectedEta(matchingRow);
  };

  return <div className="stack eta-explorer">
    <section className="explorer-intro">
      <div>
        <div className="eyebrow">Primary investigation</div>
        <h2>Compare a routing estimate with a network-aware ETA.</h2>
        <p>Select a recorded journey to see the observed travel time, each estimate's error, and the adjustment supplied by network context.</p>
      </div>
      <span className="data-badge subtle"><Info size={14} /> Recorded journey</span>
    </section>
    <section className="route-selector panel">
      <div className="selector-title"><div><span className="eyebrow">Select journey</span><h3>Origin, destination and route type</h3></div><span className="selector-note">Use a combination with available model evidence.</span></div>
      <div className="selector-grid">
        <label className="input-label">Source facility<select value={source} onChange={(e) => setSource(e.target.value)}>{sources.map((value) => <option key={value} value={value}>{friendlyFacility(value)}</option>)}</select></label>
        <label className="input-label">Destination facility<select value={destination} onChange={(e) => setDestination(e.target.value)}>{destinationOptions.map((value) => <option key={value} value={value}>{friendlyFacility(value)}</option>)}</select></label>
        <label className="input-label">Route type<select value={routeType} onChange={(e) => setRouteType(e.target.value)}>{routeTypes.map((value) => <option key={value}>{value}</option>)}</select></label>
        <button className="primary-button explore-button" onClick={explore}>Explore ETA <ChevronRight size={16} /></button>
      </div>
      {selectionMessage && <div className="selection-message"><Info size={15} />{selectionMessage}</div>}
    </section>
    <div className="eta-investigation-layout">
      <section className="panel journey-network">
        <div className="panel-heading"><div><div className="eyebrow">Observed logistics network</div><h3>{friendlyFacility(current?.source_center)} <ArrowDownRight size={14} /> {friendlyFacility(current?.destination_center)}</h3></div><span className="network-note">Abstract network view · not geographic routing</span></div>
        <NetworkSvg nodes={data.nodes} edges={data.edges} selectedHub={current?.source_center} routeSource={current?.source_center} routeDestination={current?.destination_center} onSelect={(facility) => { setSelectedHub(facility); setPage('network'); }} limit={95} />
        <div className="network-action-note">Select a highlighted facility to continue in Network. The visualization shows an analytical sample of the observed directed graph.</div>
      </section>
      <section className="panel journey-panel">
        <div className="eyebrow">Journey intelligence</div>
        <h3>{friendlyFacility(current?.source_center)} <ArrowDownRight size={14} /> {friendlyFacility(current?.destination_center)}</h3>
        <small className="secondary-id">{current?.source_center} → {current?.destination_center}</small>
        <div className="journey-meta"><span>{current?.route_type}</span><span>Observed journey</span></div>
        <div className="primary-estimates">
          <Estimate label="Observed actual" value={actualTime} kind="Observed travel time" tone="observed" />
          <Estimate label="OSRM estimate" value={osrmTime} kind="Routing baseline" tone="muted" comparison={closerEstimate === 'OSRM' ? 'closer' : 'farther'} error={osrmError} actual={actualTime} />
          <Estimate label="Network-aware ETA" value={graphsageTime} kind="GraphSAGE model prediction" tone="accent" comparison={closerEstimate === 'Network-aware ETA' ? 'closer' : 'farther'} error={graphsageError} actual={actualTime} />
          <div className={`eta-difference ${difference >= 0 ? 'higher' : 'lower'}`}><span>Model adjustment</span><strong>{difference >= 0 ? '+' : ''}{fmt(difference, 1)} <small>min</small></strong><em>vs OSRM</em></div>
        </div>
        <div className={`eta-improvement ${errorReduction >= 0 ? 'improved' : 'worse'}`}>
          <TrendingDown size={18} />
          <div><strong>OSRM was {fmt(osrmAbsoluteError, 1)} min {osrmTime <= actualTime ? 'below' : 'above'} the observed actual.</strong><span>Network-aware ETA is now {fmt(graphsageAbsoluteError, 1)} min {graphsageTime <= actualTime ? 'below' : 'above'} the observed actual{errorReductionPercent !== null ? `, reducing absolute error by ${fmt(Math.abs(errorReductionPercent), 1)}%.` : '.'}</span></div>
        </div>
        <div className="closer-estimate"><span>Closer to the observed actual</span><strong>{closerEstimate}</strong><em>{fmt(closerBy, 1)} min smaller absolute error than {closerEstimate === 'OSRM' ? 'the Network-aware ETA' : 'OSRM'}.</em></div>
        <div className="journey-context"><InfoField label="OSRM distance" value={`${fmt(current?.osrm_distance, 1)} km`} /><InfoField label="Cutoff flag" value={String(current?.is_cutoff)} /></div>
        <div className="evidence-section"><h4>Why estimates may differ</h4><EvidenceRow title="Route history" value={corridor ? `${fmt(corridor.median_delay_ratio, 2)}× typical actual / routing time · ${compact(corridor.od_leg_volume)} journeys` : 'Limited route history'} detail={corridor?.chronically_delayed ? 'This route is above the diagnostic delay threshold in the available records.' : 'No priority-route record is available for this journey.'} /></div>
        <div className="evidence-section"><EvidenceRow title="Facility exposure" value={sourceHub || destinationHub ? `${compact(Math.max(sourceHub?.affected_od_leg_volume || 0, destinationHub?.affected_od_leg_volume || 0))} recorded journeys at the higher-exposure endpoint` : 'Limited facility exposure'} detail="Exposure helps identify where to investigate; it does not establish causation." /></div>
        <div className="evidence-section"><EvidenceRow title="Network brokerage" value={sourceHub || destinationHub ? `${fmt(Math.max(sourceHub?.betweenness_centrality || 0, destinationHub?.betweenness_centrality || 0), 4)} at the higher-brokerage endpoint` : 'Network position unavailable'} detail="This is descriptive network context, not a root-cause finding." /></div>
        <div className="eta-footnote"><Info size={15} /><span>The observed actual is shown to compare this recorded journey. It would not be available when estimating a future journey.</span></div>
      </section>
    </div>
  </div>;
}

function EvidenceRow({ title, value, detail }) {
  return <div className="evidence-row"><div><strong>{title}</strong><span>{value}</span></div><p>{detail}</p></div>;
}

function InfoField({ label, value }) {
  return <div className="info-field"><span>{label}</span><strong>{safe(value)}</strong></div>;
}

function Estimate({ label, value, kind, tone = 'neutral', comparison, error, actual }) {
  const hasError = Number.isFinite(Number(error)) && Number.isFinite(Number(actual));
  const absError = hasError ? Math.abs(Number(error)) : null;
  const errorPct = hasError && Number(actual) !== 0 ? (absError / Number(actual)) * 100 : null;
  return <div className={`estimate ${tone} ${comparison || ''}`}>
    <span>{label}</span>
    <strong>{fmt(value, 1)} <small>min</small></strong>
    <em>{kind}</em>
    {hasError && <div className="estimate-error">{error >= 0 ? `${fmt(absError, 1)} min below actual` : `${fmt(absError, 1)} min above actual`} · {fmt(errorPct, 1)}% absolute error</div>}
  </div>;
}

function NetworkExplorer({ data, selectedHub, setSelectedHub }) {
  const [query, setQuery] = useState('');
  const [selectorOpen, setSelectorOpen] = useState(false);
  const [limit, setLimit] = useState(70);
  const [showMoreCorridors, setShowMoreCorridors] = useState(false);
  const facilityOptions = data.nodes
    .map((node) => node.facility)
    .filter(Boolean)
    .sort()
    .map((facility) => ({ value: facility, label: friendlyFacility(facility), meta: facility }));
  const filteredFacilities = facilityOptions
    .filter((option) => `${option.label} ${option.meta}`.toLowerCase().includes(query.toLowerCase()))
    .slice(0, 40);
  const selected = data.hubs.find((hub) => hub.facility === selectedHub);
  const edgeSubset = data.corridors
    .filter((edge) => edge.source_center === selectedHub || edge.destination_center === selectedHub)
    .sort((a, b) => Number(b.burden_above_proxy_minutes || 0) - Number(a.burden_above_proxy_minutes || 0));
  const corridorLimit = showMoreCorridors ? 8 : 3;
  const incoming = edgeSubset.filter((edge) => edge.destination_center === selectedHub).slice(0, corridorLimit);
  const outgoing = edgeSubset.filter((edge) => edge.source_center === selectedHub).slice(0, corridorLimit);
  const hasMoreCorridors = edgeSubset.length > corridorLimit;
  return <div className="stack">
    <SectionIntro kicker="Network Explorer" title="Why does this facility matter?">Explore the observed facility network and focus on the routes and exposure that make a location worth investigating.</SectionIntro>
    <div className="network-layout">
      <section className="panel network-canvas-panel">
        <div className="panel-heading"><div><div className="eyebrow">Network view</div><h3>{compact(data.graphStats.full_nodes)} facilities · {compact(data.graphStats.full_edges)} routes between facilities</h3><p className="panel-subnote">Abstract view of the observed network. Use the selector to focus on a facility and its connected routes.</p></div><div className="network-legend"><span><i className="legend-node hub" /> selected</span><span><i className="legend-node" /> facility</span></div></div>
        <NetworkSvg nodes={data.nodes} edges={data.edges} selectedHub={selectedHub} onSelect={setSelectedHub} limit={limit} />
        <div className="range-row"><span>Visible corridor sample</span><input type="range" min="30" max="180" value={limit} onChange={(e) => setLimit(Number(e.target.value))} /><strong>{limit}</strong></div>
      </section>
      <section className="panel network-detail-panel">
        <div className="panel-heading"><div><div className="eyebrow">Facility selector</div><h3>Choose a facility</h3></div><Search size={17} className="muted-icon" /></div>
        <div className="search-select">
          <input value={query} onFocus={() => setSelectorOpen(true)} onChange={(e) => { setQuery(e.target.value); setSelectorOpen(true); }} placeholder="Search facility" aria-label="Search facility" />
          {selectorOpen && <div className="search-select-menu">{filteredFacilities.map((option) => <button key={option.value} onClick={() => { setSelectedHub(option.value); setQuery(''); setSelectorOpen(false); }}><strong>{option.label}</strong><small>{option.meta}</small></button>)}{filteredFacilities.length === 0 && <div className="search-select-empty">No matching facilities</div>}</div>}
        </div>
        {selected ? <div className="selected-detail">
          <div className="selected-title"><span className="eyebrow">Selected facility</span><h3>{friendlyFacility(selected.facility)}</h3><small className="secondary-id">Original ID: {selected.facility}</small></div>
          <div className="profile-metrics">
            <ProfileMetric label="Recorded journeys" value={`${fmt(selected.affected_od_leg_volume, 0)} journeys`} detail="Recorded journeys associated with this facility." />
            <ProfileMetric label="Excess travel-time burden" value={`${fmt(selected.burden_above_proxy_minutes, 1)} min`} detail="Total time above the 1.20 × routing diagnostic threshold across affected records." />
            <ProfileMetric label="Direct network connections" value={`${selected.total_degree} connections`} detail="Number of connected facilities in the observed network." />
            <ProfileMetric label="Network brokerage" value={brokerageLabel(selected.betweenness_centrality)} detail="Relative measure of how often this facility lies on shortest paths through the training-history network." />
          </div>
          <div className="detail-block operational-callout"><span>Why investigate this facility?</span><p>{fmt(selected.affected_od_leg_volume, 0)} recorded journeys are associated with this facility, with {compact(selected.burden_above_proxy_minutes)} minutes of excess travel-time burden.</p><p>{selected.diagnostic_explanation?.split(';')[0]}</p></div>
          <div className="detail-block investigation-callout"><span>What to investigate</span><p>{selected.candidate_intervention}</p></div>
          <div className="detail-block"><span>Connected routes</span><div className="corridor-groups"><CorridorGroup title="Incoming routes" rows={incoming} /><CorridorGroup title="Outgoing routes" rows={outgoing} /></div>{hasMoreCorridors && <button className="show-more-button" onClick={() => setShowMoreCorridors((value) => !value)}>{showMoreCorridors ? 'Show fewer' : 'Show more connected routes'}</button>}</div>
        </div> : <div className="empty-profile">Select a facility to inspect its exposure, network position and connected routes.</div>}
      </section>
    </div>
  </div>;
}

function ProfileMetric({ label, value, detail }) {
  return <div className="profile-metric" title={detail}><span>{label}</span><strong>{value}</strong><small>{detail}</small></div>;
}

function CorridorGroup({ title, rows }) {
  return <div className="corridor-group"><strong>{title}</strong>{rows.length ? rows.map((row) => <div className="corridor-row" key={`${row.source_center}-${row.destination_center}`}><div><span>{friendlyCorridor(row.source_center, row.destination_center)}</span><small>{compact(row.od_leg_volume)} journeys · {compact(row.burden_above_proxy_minutes)} min excess burden</small></div><em>{fmt(row.median_delay_ratio, 2)}× typical</em></div>) : <small className="muted-empty">No connected priority routes</small>}</div>;
}

function NetworkSvg({ nodes, edges, selectedHub, routeSource, routeDestination, onSelect, limit }) {
  const width = 760;
  const height = 410;
  const requiredFacilities = new Set([selectedHub, routeSource, routeDestination].filter(Boolean));
  const chosen = [...new Map([...nodes.slice(0, Math.min(nodes.length, 180)), ...nodes.filter((node) => requiredFacilities.has(node.facility))].map((node) => [node.facility, node])).values()];
  const nodeMap = new Map(chosen.map((n, i) => [n.facility, { ...n, x: 30 + ((i * 83) % 700), y: 30 + ((i * 47) % 345) }]));
  const visibleEdges = edges.filter((e) => nodeMap.has(e.source_center) && nodeMap.has(e.destination_center)).slice(0, limit);
  return <div className="network-svg-wrap"><svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label="Directed facility network">
    <defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 z" fill="#aab6b0" /></marker></defs>
    {visibleEdges.map((edge, i) => { const a = nodeMap.get(edge.source_center); const b = nodeMap.get(edge.destination_center); const isJourney = edge.source_center === routeSource && edge.destination_center === routeDestination; const touchesSelection = edge.source_center === selectedHub || edge.destination_center === selectedHub; return <line key={`${edge.source_center}-${edge.destination_center}-${i}`} x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={isJourney ? '#b35f45' : touchesSelection ? '#2f6f95' : '#c8d2d7'} strokeWidth={isJourney ? 3 : touchesSelection ? 1.8 : 0.8} markerEnd="url(#arrow)" opacity={isJourney || touchesSelection ? 0.95 : 0.48} />; })}
     {Array.from(nodeMap.values()).map((node) => { const isJourneyNode = node.facility === routeSource || node.facility === routeDestination; return <g key={node.facility} onClick={() => onSelect(node.facility)} className="svg-node"><circle cx={node.x} cy={node.y} r={isJourneyNode ? 6.5 : node.facility === selectedHub ? 7 : 3.2} fill={isJourneyNode ? '#b35f45' : node.facility === selectedHub ? '#2f6f95' : '#5f8ca6'} opacity={node.facility === selectedHub || isJourneyNode ? 1 : 0.82} /><title>{friendlyFacility(node.facility)} ({node.facility})</title></g>; })}
  </svg><div className="network-caption">Click a facility node or use the facility lookup. The visualization shows a readable sample of the full directed graph.</div></div>;
}

function Bottlenecks({ data, setSelectedHub, setSelectedCorridor, setPage }) {
  const hubChart = data.hubs.slice(0, 5).map((hub, index) => ({
    name: friendlyFacility(hub.facility),
    burden: Number(hub.burden_above_proxy_minutes || 0),
    rank: index + 1,
  }));
  return <div className="stack">
    <SectionIntro kicker="Operational priorities" title="Where should operations look first?">Use excess travel-time burden and network exposure to focus investigation. These rankings identify where to look, not what caused the delay.</SectionIntro>
    <section className="panel priority-visual"><SectionIntro kicker="Facilities to investigate" title="Where excess time is concentrated" action={<span className="unit-note">minutes</span>} /><div className="priority-chart"><ResponsiveContainer width="100%" height={260}><BarChart data={hubChart} layout="vertical" margin={{ top: 4, right: 20, left: 18, bottom: 4 }}><CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#e2e6e1" /><XAxis type="number" tickFormatter={(value) => compact(value)} tick={{ fill: '#64706b', fontSize: 11 }} axisLine={false} tickLine={false} /><YAxis type="category" dataKey="name" width={105} tick={{ fill: '#202a33', fontSize: 11 }} axisLine={false} tickLine={false} /><Tooltip formatter={(value) => [`${fmt(value, 1)} min`, 'Excess travel-time burden']} /><Bar dataKey="burden" fill="#2f6f95" radius={[0, 3, 3, 0]} onClick={(entry) => { const hub = data.hubs.find((row) => friendlyFacility(row.facility) === entry.name); if (hub) { setSelectedHub(hub.facility); setPage('network'); } }} /></BarChart></ResponsiveContainer></div><div className="threshold-note"><Info size={14} /> Diagnostic delay threshold: actual travel time above 1.20× routing time. Used to identify patterns for investigation, not a contractual SLA.</div></section>
    <section className="panel"><SectionIntro kicker="Top facilities" title="Investigation ranking" /><HubTable hubs={data.hubs.slice(0, 5)} onSelect={(hub) => { setSelectedHub(hub.facility); setPage('network'); }} /></section>
    <section className="panel"><SectionIntro kicker="Priority routes" title="Routes worth investigating next" /><CorridorTable corridors={data.corridors.slice(0, 12)} onSelect={(corridor) => { setSelectedCorridor(`${corridor.source_center} -> ${corridor.destination_center}`); setPage('intervention'); }} /></section>
  </div>;
}

function HubTable({ hubs, onSelect, compact: compactMode }) {
  return <div className={`table-wrap ${compactMode ? 'compact-table' : ''}`}><table><thead><tr><th>Rank</th><th>Facility</th><th>Recorded journeys</th><th>Excess burden</th><th>Typical actual / routing</th><th>Connections</th><th>Why investigate</th><th /></tr></thead><tbody>{hubs.map((hub, i) => <tr key={hub.facility} onClick={() => onSelect(hub)}><td><span className="rank">{i + 1}</span></td><td><strong>{friendlyFacility(hub.facility)}</strong><small className="table-secondary-id">Original ID: {hub.facility}</small></td><td>{compact(hub.affected_od_leg_volume)}</td><td>{compact(hub.burden_above_proxy_minutes)} min</td><td>{fmt(hub.median_delay_ratio, 2)}×</td><td>{hub.total_degree}</td><td>{hub.diagnostic_explanation?.split(';')[0]}</td><td><ChevronRight size={16} /></td></tr>)}</tbody></table></div>;
}

function CorridorTable({ corridors, onSelect }) {
  return <div className="table-wrap"><table><thead><tr><th>Rank</th><th>Route between facilities</th><th>Recorded journeys</th><th>Excess burden</th><th>Typical actual / routing</th><th>Priority score</th><th>Above threshold</th><th /></tr></thead><tbody>{corridors.map((corridor, i) => <tr key={`${corridor.source_center}-${corridor.destination_center}`} onClick={() => onSelect(corridor)}><td><span className="rank">{i + 1}</span></td><td><strong>{friendlyCorridor(corridor.source_center, corridor.destination_center)}</strong><small className="table-secondary-id">Original IDs retained for traceability</small></td><td>{compact(corridor.od_leg_volume)}</td><td>{compact(corridor.burden_above_proxy_minutes)} min</td><td>{fmt(corridor.median_delay_ratio, 2)}×</td><td>{fmt(corridor.corridor_priority_score, 3)}</td><td><span className="proxy-badge">{corridor.chronically_delayed ? 'Yes' : 'No'}</span></td><td><ChevronRight size={16} /></td></tr>)}</tbody></table></div>;
}

function Intervention({ data, selectedHub, setSelectedHub, selectedCorridor, setSelectedCorridor }) {
  const corridor = data.corridors.find((row) => `${row.source_center} -> ${row.destination_center}` === selectedCorridor) || data.corridors.find((row) => `${row.source_center} -> ${row.destination_center}` === 'IND000000ACB -> IND562132AAA') || data.corridors[0];
  const hub = data.hubs.find((row) => row.facility === selectedHub) || data.hubs[0];
  const [entity, setEntity] = useState('hub');
  const [hubSearch, setHubSearch] = useState('');
  const [corridorSearch, setCorridorSearch] = useState('');
  const target = entity === 'hub' ? hub : corridor;
  const targetKey = entity === 'hub' ? target.facility : `${target.source_center} -> ${target.destination_center}`;
  const observedBurden = Number(target?.burden_above_proxy_minutes || 0);
  const scenarios = [0.1, 0.2, 0.3].map((reduction) => ({
    reduction,
    observed: observedBurden,
    recovered: observedBurden * reduction,
    remaining: observedBurden * (1 - reduction),
  }));
  const hubOptions = data.hubs.slice(0, 25).map((row) => ({ value: row.facility, label: friendlyFacility(row.facility), meta: `${fmt(row.affected_od_leg_volume, 0)} affected legs` }));
  const corridorOptions = data.corridors.slice(0, 40).map((row) => ({ value: `${row.source_center} -> ${row.destination_center}`, label: friendlyCorridor(row.source_center, row.destination_center), meta: `${compact(row.od_leg_volume)} legs · ${compact(row.burden_above_proxy_minutes)} min burden` }));
  const selectedOption = entity === 'hub' ? hubOptions.find((option) => option.value === targetKey) : corridorOptions.find((option) => option.value === targetKey);
  return <div className="stack">
    <SectionIntro kicker="Intervention scenarios" title="What if we reduced the measured delay burden?">Select a facility or route to explore how proportional improvements would change the observed excess travel-time burden.</SectionIntro>
    <section className="panel intervention-controls"><div className="segmented"><button className={entity === 'hub' ? 'active' : ''} onClick={() => setEntity('hub')}>Hub</button><button className={entity === 'corridor' ? 'active' : ''} onClick={() => setEntity('corridor')}>Corridor</button></div>{entity === 'hub' ? <SearchSelect label="Selected hub" value={targetKey} onChange={setSelectedHub} options={hubOptions} query={hubSearch} setQuery={setHubSearch} /> : <SearchSelect label="Selected corridor" value={targetKey} onChange={setSelectedCorridor} options={corridorOptions} query={corridorSearch} setQuery={setCorridorSearch} />}</section>
    <div className="intervention-summary"><div className="panel summary-lead"><div className="eyebrow">{entity === 'hub' ? 'Selected facility' : 'Selected route'}</div><h3>{selectedOption?.label || (entity === 'hub' ? friendlyFacility(targetKey) : friendlyCorridor(target.source_center, target.destination_center))}</h3><small className="secondary-id">Original ID: {targetKey}</small><div className="summary-number">{fmt(observedBurden, 1)} <small>current excess travel-time burden · min</small></div><div className="summary-facts"><span><strong>{fmt(entity === 'hub' ? target.affected_od_leg_volume : target.od_leg_volume, 0)}</strong> recorded journeys</span><span><strong>{fmt(target.median_delay_ratio, 2)}×</strong> typical actual / routing</span></div><p>{entity === 'hub' ? target.candidate_intervention : 'Review operating windows, cutoff adherence, handoffs, and missed connections on this route.'}</p></div><div className="panel summary-chart"><div className="chart-heading"><h3>How much burden remains?</h3><span>minutes</span></div><ResponsiveContainer width="100%" height={240}><BarChart data={scenarios.map((row) => ({ scenario: `${Math.round(row.reduction * 100)}%`, remaining: row.remaining, recovered: row.recovered }))} margin={{ top: 10, right: 18, left: -12, bottom: 0 }}><CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e6e1" /><XAxis dataKey="scenario" tick={{ fill: '#64706b', fontSize: 12 }} axisLine={false} tickLine={false} /><YAxis tick={{ fill: '#64706b', fontSize: 11 }} tickFormatter={(value) => compact(value)} axisLine={false} tickLine={false} /><Tooltip formatter={(value, name) => [`${fmt(value, 1)} min`, name === 'remaining' ? 'Burden remaining' : 'Burden recovered']} /><Legend /><Bar dataKey="remaining" name="Burden remaining" fill="#6c8797" radius={[2, 2, 0, 0]} /><Bar dataKey="recovered" name="Burden recovered" fill="#b35f45" radius={[2, 2, 0, 0]} /></BarChart></ResponsiveContainer><div className="scenario-note">Scenario assumption · proportional reduction in observed burden. This is not a forecast, saving, or guaranteed outcome.</div></div></div>
    <section className="panel"><SectionIntro kicker="Scenario results" title="Observed burden and hypothetical reduction" /><div className="scenario-table"><div className="scenario-table-head"><span>Scenario</span><span>Observed burden</span><span>Burden recovered</span><span>Remaining burden</span></div>{scenarios.map((row) => <div className="scenario-table-row" key={row.reduction}><strong>{Math.round(row.reduction * 100)}%</strong><span>{compact(row.observed)} min</span><span className="positive">{compact(row.recovered)} min</span><span>{compact(row.remaining)} min</span></div>)}</div></section>
  </div>;
}

function SearchSelect({ label, value, onChange, options, query, setQuery }) {
  const [open, setOpen] = useState(false);
  const filtered = options.filter((option) => `${option.label} ${option.meta} ${option.value}`.toLowerCase().includes(query.toLowerCase())).slice(0, 30);
  const selected = options.find((option) => option.value === value);
  return <div className="search-select-wrap"><label className="input-label">{label}<input value={open ? query : selected?.label || ''} onFocus={() => { setOpen(true); setQuery(''); }} onChange={(e) => { setQuery(e.target.value); setOpen(true); }} placeholder={selected?.label || `Search ${label.toLowerCase()}`} aria-label={label} /></label>{open && <div className="search-select-menu intervention-menu">{filtered.map((option) => <button key={option.value} onClick={() => { onChange(option.value); setQuery(''); setOpen(false); }}><strong>{option.label}</strong><small>{option.meta} · {option.value}</small></button>)}{filtered.length === 0 && <div className="search-select-empty">No matching options</div>}</div>}</div>;
}

function RouteType({ data }) {
  const uncertainty = data.routeUncertainty;
  const meta = data.routeMeta.overall_framework;
  const matched = uncertainty.find((row) => row.item === 'equal-pair-weighted observed difference FTL minus Carting');
  const model = uncertainty.find((row) => row.item === 'route-type counterfactual contrast');
  const chartData = [{ name: 'Observed matched', minutes: Number(matched?.value || 0) }, { name: 'GraphSAGE contrast', minutes: Number(model?.value || 0) }];
  const pairRows = data.routeFramework || [];
  const observedInterval = data.routeMeta.observed_matched_difference || {};
  const [pairQuery, setPairQuery] = useState('');
  const [selectedPairKey, setSelectedPairKey] = useState('');
  const filteredPairs = useMemo(
    () => pairRows.filter((row) => `${friendlyFacility(row.source_center)} ${friendlyFacility(row.destination_center)} ${row.source_center} ${row.destination_center}`.toLowerCase().includes(pairQuery.toLowerCase())).slice(0, 23),
    [pairRows, pairQuery],
  );
  const selectedPair = pairRows.find((row) => `${row.source_center} -> ${row.destination_center}` === selectedPairKey) || filteredPairs[0] || pairRows[0];
  return <div className="stack">
    <SectionIntro kicker="Decision framework" title="FTL vs Carting: keep the default honest."><strong>No confident recommendation.</strong> The dataset supports conditional decision support, not a causal route-type preference.</SectionIntro>
    <section className="route-decision-banner"><div><div className="eyebrow">Overall framework decision</div><h2>No confident recommendation</h2><p>Only 23 of 2,783 OD pairs contain both route types. The matched evidence is uncertain, and the model contrast is counterfactual rather than causal.</p></div><div className="decision-mark"><ShieldAlert size={26} /><span>Insufficient evidence</span></div></section>
    <div className="grid-2">
      <section className="panel"><SectionIntro kicker="Matched OD evidence" title="Observed difference is not decisive" /><div className="big-stat">{fmt(meta.predicted_time_difference_minutes, 2)} <small>min GraphSAGE contrast, FTL − Carting</small></div><div className="uncertainty-line"><span>Observed matched difference</span><strong>+{fmt(matched?.value, 2)} min</strong><em>95% CI {matched?.uncertainty?.replace('bootstrap 95% CI across matched OD-pair mean differences', '').trim() || '−5.78 to +13.80 min'}</em></div><IntervalPlot lower={observedInterval.lower_95} point={observedInterval.mean} upper={observedInterval.upper_95} /><div className="route-facts"><InfoField label="Matched OD pairs" value="23" /><InfoField label="FTL observations" value="13,940" /><InfoField label="Carting observations" value="12,429" /><InfoField label="Evidence strength" value="Insufficient" /></div></section>
      <section className="panel chart-panel"><SectionIntro kicker="Time difference" title="Two evidence types, clearly separated" /><div className="chart-wrap"><ResponsiveContainer width="100%" height={220}><BarChart data={chartData} layout="vertical" margin={{ top: 8, right: 10, left: 16, bottom: 0 }}><CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#e2e6e1" /><XAxis type="number" tick={{ fill: '#64706b', fontSize: 12 }} axisLine={false} tickLine={false} /><YAxis type="category" dataKey="name" width={120} tick={{ fill: '#64706b', fontSize: 11 }} axisLine={false} tickLine={false} /><Tooltip formatter={(value) => [`${fmt(value, 2)} min`, 'Difference']} /><Bar dataKey="minutes" radius={[0, 4, 4, 0]}><Cell fill="#8a9790" /><Cell fill="#c96d3d" /></Bar></BarChart></ResponsiveContainer></div><div className="chart-note"><span className="legend-dot observed" /> Observed matched evidence <span className="legend-dot model" /> Model-derived contrast</div></section>
    </div>
    <section className="panel matched-explorer">
      <SectionIntro kicker="Matched OD evidence" title="Explore the 23 matched OD pairs">Select a pair to compare the observed route-type averages with the model-derived contrast. These are observational comparisons, not causal estimates.</SectionIntro>
      <div className="matched-explorer-grid">
        <div className="matched-pair-list">
          <label className="input-label">Search matched pairs<input value={pairQuery} onChange={(event) => setPairQuery(event.target.value)} placeholder="Search facility or corridor" /></label>
          <div className="matched-pair-options">{filteredPairs.map((row) => { const key = `${row.source_center} -> ${row.destination_center}`; return <button key={key} className={selectedPair === row ? 'selected' : ''} onClick={() => setSelectedPairKey(key)}><strong>{friendlyCorridor(row.source_center, row.destination_center)}</strong><span>{fmt(row.ftl_n, 0)} FTL · {fmt(row.carting_n, 0)} Carting · {fmt(row.observed_difference_ftl_minus_carting_minutes, 1)} min observed difference</span></button>; })}{filteredPairs.length === 0 && <div className="search-select-empty">No matched OD pairs found</div>}</div>
        </div>
        {selectedPair && <div className="matched-pair-detail"><div className="eyebrow">Selected matched pair</div><h3>{friendlyCorridor(selectedPair.source_center, selectedPair.destination_center)}</h3><small className="secondary-id">{selectedPair.source_center} → {selectedPair.destination_center}</small><div className="route-facts"><InfoField label="FTL observations" value={fmt(selectedPair.ftl_n, 0)} /><InfoField label="Carting observations" value={fmt(selectedPair.carting_n, 0)} /><InfoField label="Mean FTL actual time" value={`${fmt(selectedPair.ftl_mean_actual_time, 1)} min`} /><InfoField label="Mean Carting actual time" value={`${fmt(selectedPair.carting_mean_actual_time, 1)} min`} /></div><div className="pair-comparison"><div><span>Observed difference</span><strong>{fmt(selectedPair.observed_difference_ftl_minus_carting_minutes, 1)} min</strong><small>FTL − Carting; descriptive matched evidence</small></div><div><span>Model-derived contrast</span><strong>{fmt(selectedPair.predicted_difference_ftl_minus_carting_minutes, 1)} min</strong><small>GraphSAGE contrast; not causal evidence</small></div></div></div>}
      </div>
    </section>
    <section className="panel actionable-route-evidence"><SectionIntro kicker="Next evidence" title="What would make this actionable?" /><p>A stronger route-type decision would require more same-OD observations for both route types, route feasibility and capacity constraints, service commitments, route-specific operating conditions, transportation cost information, and stronger matched or controlled evidence.</p><p>Until those inputs are available, this tool should support investigation rather than a universal route-type switch.</p></section>
    <section className="panel route-rule"><div className="rule-icon"><Target size={20} /></div><div><h3>Decision rule</h3><p>Return FTL, Carting, or No confident recommendation only when matched evidence and model direction agree with sufficient support. Current evidence does not clear that bar, so the system defaults to no confident recommendation.</p></div></section>
  </div>;
}

function IntervalPlot({ lower, point, upper }) {
  const values = [Number(lower), Number(point), Number(upper)].filter(Number.isFinite);
  if (values.length !== 3) return null;
  const domainMin = Math.min(-10, lower - 5);
  const domainMax = Math.max(10, upper + 5);
  const position = (value) => `${((value - domainMin) / (domainMax - domainMin)) * 100}%`;
  return <div className="interval-plot" role="img" aria-label={`Observed matched difference ${fmt(point, 2)} minutes with 95 percent confidence interval from ${fmt(lower, 2)} to ${fmt(upper, 2)} minutes; zero reference included`}>
    <div className="interval-labels"><span>FTL faster</span><span>FTL slower</span></div>
    <div className="interval-track"><span className="interval-zero" style={{ left: position(0) }} /><span className="interval-range" style={{ left: position(lower), width: `calc(${position(upper)} - ${position(lower)})` }} /><span className="interval-point" style={{ left: position(point) }} /></div>
    <div className="interval-values"><span>{fmt(lower, 2)} min</span><strong>0 reference</strong><span>{fmt(upper, 2)} min</span></div>
  </div>;
}

function Methodology({ data }) {
  const steps = ['Raw data', 'Canonical OD legs', 'Leakage-safe features', 'OSRM', 'CatBoost', 'Graph features', 'Node2Vec', 'GraphSAGE', 'Network intelligence'];
  return <div className="stack">
    <SectionIntro kicker="How the intelligence is built" title="A traceable path from raw observations to operational priorities.">The product is a presentation layer over validated Phase 1–11 artifacts. No new model training or analytical changes happen here.</SectionIntro>
    <section className="pipeline-band">{steps.map((step, index) => <React.Fragment key={step}><div className={`pipeline-step ${index === steps.length - 1 ? 'final' : ''}`}><strong>{step}</strong></div>{index < steps.length - 1 && <ChevronRight className="pipeline-arrow" size={17} />}</React.Fragment>)}</section>
    <div className="grid-2">
      <section className="panel"><SectionIntro kicker="Prediction contract" title="What is available at prediction time?" /><div className="definition-list"><Definition term="Target" copy="Cumulative actual_time at the canonical OD-leg prediction observation." /><Definition term="Allowed inputs" copy="OSRM time and distance, route type, source and destination, route schedule, cutoff flag, and timestamp-derived context." /><Definition term="Graph context" copy="Training-history structural features, corridor history, and learned representations generated without future or test targets." /><Definition term="Evaluation" copy="Frozen temporal train / validation / test split. Test data remains untouched until final evaluation." /></div></section>
      <section className="panel"><SectionIntro kicker="Evidence boundaries" title="What this product does not claim" /><div className="definition-list"><Definition term="Not live" copy="The current experience is an offline historical demonstration, not a production or real-time ETA system." /><Definition term="Not causal" copy="Hub rankings identify where to investigate; they do not prove capacity, staffing, queue, handoff, or route-type causes." /><Definition term="Not an SLA" copy="The 1.20 actual-time / OSRM ratio is a diagnostic proxy, not a contractual breach label." /><Definition term="Not financial" copy="Revenue, cost, margin, penalty, capacity, and staffing fields are absent, so financial impact is not calculated." /></div></section>
    </div>
    <section className="panel"><SectionIntro kicker="Validated test-set progression" title="Model comparison" /><MetricStrip data={data} /></section>
  </div>;
}

function Definition({ term, copy }) {
  return <div className="definition"><strong>{term}</strong><span>{copy}</span></div>;
}

createRoot(document.getElementById('root')).render(<App />);
