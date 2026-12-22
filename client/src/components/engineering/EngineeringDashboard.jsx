/* eslint-disable */
/**
 * TITLE: WILSY OS Engineering Dashboard source-observation surface
 * AUTHORITY: Wilsy OS Core Governance; EOS and hosted workflow adapters own execution truth.
 * EPITOME: Presents legacy engineering records without fabricating CI, deployment or coverage metrics.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/engineering/EngineeringDashboard.jsx
 * COLLABORATION / OWNERSHIP: FounderDashboard lazy route, engineeringService and canonical Headquarters release desk.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: 1.5.0-ENGINEERING-POS-OPERATIONS mounts the authenticated POS workspace and evidence-based competitor review as first-class Engineering tabs; no EOS authority or financial boundary changes.
 * CHANGELOG: 1.4.0-SOURCE-OBSERVATION-ONLY removes fabricated release metrics; source observations are required.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Tenant context remains source-scoped; no credentials or provider secrets are rendered.
 * TENANT BOUNDARY: Existing authenticated tenant context is preserved; no cross-tenant reads are introduced.
 * AUTHORITY BOUNDARY: This legacy client cannot authorize release, deployment, rollback or CI claims.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 * ╔════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╗
 * ║ WILSY OS - SOVEREIGN ENGINEERING SUITE [V1.3.0-FINAL]                                                                                  ║
 * ║ [CI/CD | REPOSITORIES | TESTING | ARTIFACTS | DEPLOYMENTS | DOCUMENTATION | LIVE TELEMETRY | PAGINATION]                               ║
 * ╠════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╣
 * ║ VERSION: 1.4.0-SOURCE-OBSERVATION-ONLY | SOURCE-OWNED RELEASE TRUTH                                                                     ║
 * ║ ABSOLUTE PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/engineering/EngineeringDashboard.jsx                       ║
 * ╠════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╣
 * ║ 👥 COLLABORATION & SOVEREIGN SIGN-OFF:                                                                                                 ║
 * ║ • Wilson Khanyezi (Founder/CEO) – Mandated unified engineering dashboard with cryptographic audit and pagination.                        ║
 * ║ • AI Engineering – Removed fabricated release metrics; values now require an admitted source observation.                              ║
 * ╚════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╝
 */

import React, { useState, useEffect, useCallback, useMemo } from 'react';
import {
  GitBranch, Rocket, TestTube, Package, CloudUpload, BookOpen,
  Search, Download, RefreshCw, Edit, Trash2, Plus
} from 'lucide-react';
import { useTenants } from '../../contexts/tenantContext';
import { useTelemetryFeed } from '../../hooks/useTelemetryFeed';
import { exportCSV } from '../../utils/exportHelpers';
import * as engineeringService from '../../services/engineeringService';
import styles from '../sovereign/FounderDashboard.module.css';
const POSWorkspace = React.lazy(() => import('../pos/POSWorkspace'));

const TAB_TO_MODAL_MAP = Object.freeze({
  pipelines: 'pipeline',
  repositories: 'repository',
  tests: 'test',
  artifacts: 'artifact',
  deployments: 'deployment',
  documentation: 'doc'
});

const TAB_TO_LABEL_MAP = Object.freeze({
  pipelines: 'PIPELINE',
  repositories: 'REPOSITORY',
  tests: 'TEST',
  artifacts: 'ARTIFACT',
  deployments: 'DEPLOYMENT',
  documentation: 'DOC'
});

/**
 * Sovereign Engineering Dashboard – Unified interface for all engineering modules.
 * @returns {JSX.Element}
 */

/**
 * @function EngineeringDashboard
 * @memberof WILSY_OS_CORE
 * @description Sovereign-grade production utility node optimized for 10-generation architectural distribution.
 * @returns {any} Core framework computing feedback runtime matrix data
 */
const EngineeringDashboard = () => {
  const { activeTenant } = useTenants();
  const tenantId = activeTenant?.tenantId || 'MASTER';

  // UI state
  const [activeTab, setActiveTab] = useState('pipelines');
  const [loading, setLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');

  // Pagination states
  const [pageStates, setPageStates] = useState({
    pipelines: { offset: 0, limit: 10 },
    repositories: { offset: 0, limit: 10 },
    tests: { offset: 0, limit: 10 },
    artifacts: { offset: 0, limit: 10 },
    deployments: { offset: 0, limit: 10 },
    documentation: { offset: 0, limit: 10 }
  });

  // Data states
  const [pipelines, setPipelines] = useState({ items: [], total: 0, hasMore: false });
  const [repositories, setRepositories] = useState({ items: [], total: 0, hasMore: false });
  const [tests, setTests] = useState({ items: [], total: 0, hasMore: false });
  const [artifacts, setArtifacts] = useState({ items: [], total: 0, hasMore: false });
  const [deployments, setDeployments] = useState({ items: [], total: 0, hasMore: false });
  const [documentation, setDocumentation] = useState({ items: [], total: 0, hasMore: false });
  const [metrics, setMetrics] = useState(null);

  // Modal state
  const [showModal, setShowModal] = useState(false);
  const [editingItem, setEditingItem] = useState(null);
  const [modalType, setModalType] = useState('pipeline');

  // Telemetry feed for engineering events
  const { events: telemetryEvents } = useTelemetryFeed(tenantId);
  const engineeringActivities = useMemo(() => {
    return telemetryEvents
      .filter(ev => ev.eventType?.toUpperCase().includes('ENG_'))
      .slice(0, 8);
  }, [telemetryEvents]);

  /**
   * Fetches real-time workspace productivity counters.
   * @returns {Promise<void>}
   */
  const fetchMetrics = useCallback(async () => {
    // This legacy surface has no canonical EOS metrics adapter. Never show
    // constants as deployment, CI or test evidence; the release desk owns
    // source-backed observations when an admitted provider is available.
    setMetrics(null);
  }, []);

  /**
   * Fetches target database listings tailored to the active tab.
   * @param {string} tabName - Tab identifier.
   * @param {Object} targetPage - Pagination object.
   * @returns {Promise<void>}
   */
  const fetchTabData = useCallback(async (tabName, targetPage) => {
    switch (tabName) {
      case 'pipelines':
        setPipelines(await engineeringService.getPipelines(tenantId, { limit: targetPage.limit, offset: targetPage.offset, search: searchTerm }));
        break;
      case 'repositories':
        setRepositories(await engineeringService.getRepositories(tenantId, { limit: targetPage.limit, offset: targetPage.offset }));
        break;
      case 'tests':
        setTests(await engineeringService.getTests(tenantId, { limit: targetPage.limit, offset: targetPage.offset }));
        break;
      case 'artifacts':
        setArtifacts(await engineeringService.getArtifacts(tenantId, { limit: targetPage.limit, offset: targetPage.offset }));
        break;
      case 'deployments':
        setDeployments(await engineeringService.getDeployments(tenantId, { limit: targetPage.limit, offset: targetPage.offset }));
        break;
      case 'documentation':
        setDocumentation(await engineeringService.getDocumentation(tenantId, { limit: targetPage.limit, offset: targetPage.offset }));
        break;
      default:
        break;
    }
  }, [tenantId, searchTerm]);

  /**
   * Loads all data for all tabs.
   * @returns {Promise<void>}
   */
  const loadAllData = useCallback(async () => {
    setIsRefreshing(true);
    await Promise.all([
      fetchMetrics(),
      fetchTabData('pipelines', pageStates.pipelines),
      fetchTabData('repositories', pageStates.repositories),
      fetchTabData('tests', pageStates.tests),
      fetchTabData('artifacts', pageStates.artifacts),
      fetchTabData('deployments', pageStates.deployments),
      fetchTabData('documentation', pageStates.documentation)
    ]);
    setIsRefreshing(false);
  }, [pageStates, fetchTabData, fetchMetrics]);

  // Initial load
  useEffect(() => {
    
/**
 * @function init
 * @memberof WILSY_OS_CORE
 * @description Sovereign-grade production utility node optimized for 10-generation architectural distribution.
 * @returns {any} Core framework computing feedback runtime matrix data
 */
const init = async () => {
      setLoading(true);
      await loadAllData();
      setLoading(false);
    };
    init();
  }, []);

  // Reset offset when search term changes (pipelines only)
  useEffect(() => {
    if (activeTab === 'pipelines') {
      setPageStates(prev => ({
        ...prev,
        pipelines: { ...prev.pipelines, offset: 0 }
      }));
      fetchTabData('pipelines', { ...pageStates.pipelines, offset: 0 });
    }
  }, [searchTerm]);

  /**
   * Updates pagination offset for a given tab.
   * @param {string} tab - Tab identifier.
   * @param {boolean} increment - Next/previous.
   * @returns {Promise<void>}
   */
  
/**
 * @function updatePageOffset
 * @memberof WILSY_OS_CORE
 * @description Sovereign-grade production utility node optimized for 10-generation architectural distribution.
 * @returns {any} Core framework computing feedback runtime matrix data
 */
const updatePageOffset = async (tab, increment) => {
    const targetPage = pageStates[tab];
    const newOffset = increment ? targetPage.offset + targetPage.limit : Math.max(0, targetPage.offset - targetPage.limit);
    const updatedPage = { ...targetPage, offset: newOffset };
    setPageStates(prev => ({ ...prev, [tab]: updatedPage }));
    setIsRefreshing(true);
    await fetchTabData(tab, updatedPage);
    setIsRefreshing(false);
  };

  /**
   * Saves a new or edited record.
   * @param {Object} formData - Form data.
   * @returns {Promise<void>}
   */
  
/**
 * @function handleSave
 * @memberof WILSY_OS_CORE
 * @description Sovereign-grade production utility node optimized for 10-generation architectural distribution.
 * @returns {any} Core framework computing feedback runtime matrix data
 */
const handleSave = async (formData) => {
    try {
      setIsRefreshing(true);
      if (modalType === 'pipeline') {
        if (editingItem) await engineeringService.updatePipeline(editingItem.id, formData, tenantId);
        else await engineeringService.createPipeline(formData, tenantId);
        await fetchTabData('pipelines', pageStates.pipelines);
      } else if (modalType === 'repository') {
        if (editingItem) await engineeringService.updateRepository(editingItem.id, formData, tenantId);
        else await engineeringService.createRepository(formData, tenantId);
        await fetchTabData('repositories', pageStates.repositories);
      } else if (modalType === 'test') {
        if (editingItem) await engineeringService.updateTest(editingItem.id, formData, tenantId);
        else await engineeringService.createTest(formData, tenantId);
        await fetchTabData('tests', pageStates.tests);
      } else if (modalType === 'artifact') {
        if (editingItem) await engineeringService.deleteArtifact(editingItem.id, tenantId);
        else await engineeringService.createArtifact(formData, tenantId);
        await fetchTabData('artifacts', pageStates.artifacts);
      } else if (modalType === 'deployment') {
        if (editingItem) await engineeringService.updateDeployment(editingItem.id, formData, tenantId);
        else await engineeringService.createDeployment(formData, tenantId);
        await fetchTabData('deployments', pageStates.deployments);
      } else if (modalType === 'doc') {
        if (editingItem) await engineeringService.updateDocumentation(editingItem.id, formData, tenantId);
        await fetchTabData('documentation', pageStates.documentation);
      }
      setShowModal(false);
      setEditingItem(null);
    } catch (error) {
      console.error('[ENG] Save failed:', error);
    } finally {
      setIsRefreshing(false);
    }
  };

  /**
   * Deletes a record.
   * @param {string} id - Record ID.
   * @param {string} type - Record type.
   * @returns {Promise<void>}
   */
  
/**
 * @function handleDelete
 * @memberof WILSY_OS_CORE
 * @description Sovereign-grade production utility node optimized for 10-generation architectural distribution.
 * @returns {any} Core framework computing feedback runtime matrix data
 */
const handleDelete = async (id, type) => {
    if (!window.confirm('Confirm deletion? Action will be logged.')) return;
    try {
      setIsRefreshing(true);
      if (type === 'pipeline') await engineeringService.deletePipeline(id, tenantId);
      else if (type === 'repository') await engineeringService.deleteRepository(id, tenantId);
      else if (type === 'test') await engineeringService.deleteTest(id, tenantId);
      else if (type === 'artifact') await engineeringService.deleteArtifact(id, tenantId);
      else if (type === 'deployment') await engineeringService.deleteDeployment(id, tenantId);
      else if (type === 'doc') await engineeringService.deleteDocumentation(id, tenantId);
      await fetchTabData(activeTab, pageStates[activeTab]);
    } catch (error) {
      console.error('[ENG] Delete failed:', error);
    } finally {
      setIsRefreshing(false);
    }
  };

  /**
   * Exports current tab data to CSV.
   * @returns {Promise<void>}
   */
  
/**
 * @function handleExport
 * @memberof WILSY_OS_CORE
 * @description Sovereign-grade production utility node optimized for 10-generation architectural distribution.
 * @returns {any} Core framework computing feedback runtime matrix data
 */
const handleExport = async () => {
    try {
      setIsRefreshing(true);
      let dataset = [];
      const maxBounds = { limit: 100000, offset: 0 };
      if (activeTab === 'pipelines') dataset = (await engineeringService.getPipelines(tenantId, { ...maxBounds, search: searchTerm })).items;
      else if (activeTab === 'repositories') dataset = (await engineeringService.getRepositories(tenantId, maxBounds)).items;
      else if (activeTab === 'tests') dataset = (await engineeringService.getTests(tenantId, maxBounds)).items;
      else if (activeTab === 'artifacts') dataset = (await engineeringService.getArtifacts(tenantId, maxBounds)).items;
      else if (activeTab === 'deployments') dataset = (await engineeringService.getDeployments(tenantId, maxBounds)).items;
      else if (activeTab === 'documentation') dataset = (await engineeringService.getDocumentation(tenantId, maxBounds)).items;
      exportCSV(dataset, `wilsy_engineering_${activeTab}_exhaustive_${Date.now()}`, { tenantId });
    } catch (err) {
      console.error('[ENG-EXPORT]', err);
    } finally {
      setIsRefreshing(false);
    }
  };

  /**
   * Renders a data table with pagination.
   * @param {Array} items - Items to display.
   * @param {string[]} headers - Column headers.
   * @param {Function} renderRow - Row renderer.
   * @param {string} tabKey - Tab identifier.
   * @param {number} totalCount - Total records.
   * @returns {JSX.Element}
   */
  
/**
 * @function renderTable
 * @memberof WILSY_OS_CORE
 * @description Sovereign-grade production utility node optimized for 10-generation architectural distribution.
 * @returns {any} Core framework computing feedback runtime matrix data
 */
const renderTable = (items, headers, renderRow, tabKey, totalCount) => (
    <div style={{ position: 'relative', opacity: isRefreshing ? 0.4 : 1, transition: 'opacity 0.2s ease' }}>
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left text-gray-400 font-mono">
          <thead className="text-xs uppercase bg-gray-900 text-[#D4AF37] border-b border-gray-800">
            <tr>
              {headers.map((h) => (
                <th key={h} className="px-4 py-3">
                  {h}
                </th>
              ))}
              <th className="px-4 py-3 text-right">ACTIONS</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item, index) => (
              <React.Fragment key={item.id || item.name || item.version || item.title || index}>
                {renderRow(item)}
              </React.Fragment>
            ))}
            {items.length === 0 && (
              <tr>
                <td colSpan={headers.length + 1} className="text-center py-12 text-gray-600">
                  NO_ENGINEERING_RECORDS_FOUND
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
      {renderPagination(tabKey, totalCount)}
    </div>
  );

  /**
   * Renders pagination controls.
   * @param {string} tabKey - Tab identifier.
   * @param {number} total - Total records.
   * @returns {JSX.Element}
   */
  
/**
 * @function renderPagination
 * @memberof WILSY_OS_CORE
 * @description Sovereign-grade production utility node optimized for 10-generation architectural distribution.
 * @returns {any} Core framework computing feedback runtime matrix data
 */
const renderPagination = (tabKey, total) => {
    const pageState = pageStates[tabKey];
    const totalPages = Math.ceil(total / pageState.limit);
    return (
      <div className="flex justify-between items-center mt-4 text-xs text-gray-500 font-mono">
        <button
          onClick={() => updatePageOffset(tabKey, false)}
          disabled={pageState.offset === 0}
          className="px-3 py-1 bg-gray-900 border border-gray-800 rounded disabled:opacity-30"
        >
          PREV
        </button>
        <span>
          PAGE {Math.floor(pageState.offset / pageState.limit) + 1} / {totalPages || 1}
        </span>
        <button
          onClick={() => updatePageOffset(tabKey, true)}
          disabled={pageState.offset + pageState.limit >= total}
          className="px-3 py-1 bg-gray-900 border border-gray-800 rounded disabled:opacity-30"
        >
          NEXT
        </button>
      </div>
    );
  };

  /**
   * Renders the content of the currently active tab.
   * @returns {JSX.Element|null}
   */
  
/**
 * @function renderContent
 * @memberof WILSY_OS_CORE
 * @description Sovereign-grade production utility node optimized for 10-generation architectural distribution.
 * @returns {any} Core framework computing feedback runtime matrix data
 */
const renderContent = () => {
    switch (activeTab) {
      case 'pipelines':
        return renderTable(pipelines.items, ['Pipeline Name', 'Status', 'Last Run', 'Duration', 'Success Rate'], (item) => (
          <tr key={item.id} className="border-b border-gray-900 hover:bg-gray-900/40">
            <td className="px-4 py-3 font-bold text-white">{item.name}</td>
            <td className="px-4 py-3 text-xs">
              <span className={`px-2 py-0.5 rounded-sm uppercase tracking-wider text-[10px] ${item.status === 'success' ? 'bg-green-950 text-green-400' : item.status === 'failed' ? 'bg-red-950 text-red-400' : 'bg-yellow-950 text-yellow-400'}`}>
                {item.status}
              </span>
            </td>
            <td className="px-4 py-3 text-xs">{item.lastRun ? new Date(item.lastRun).toLocaleString() : '-'}</td>
            <td className="px-4 py-3 text-xs text-white">{item.duration}s</td>
            <td className="px-4 py-3 text-xs text-[#D4AF37] font-bold">{item.successRate}%</td>
            <td className="px-4 py-3 text-right">
              <button onClick={() => { setEditingItem(item); setModalType('pipeline'); setShowModal(true); }} className="text-[#D4AF37] mr-3"><Edit size={14} /></button>
              <button onClick={() => handleDelete(item.id, 'pipeline')} className="text-red-600"><Trash2 size={14} /></button>
            </td>
          </tr>
        ), 'pipelines', pipelines.total);
      case 'repositories':
        return renderTable(repositories.items, ['Repository', 'Language', 'Stars', 'Forks', 'Last Commit'], (item) => (
          <tr key={item.id} className="border-b border-gray-900 hover:bg-gray-900/40">
            <td className="px-4 py-3 font-bold text-white">{item.name}</td>
            <td className="px-4 py-3 text-xs text-gray-400 uppercase">{item.language}</td>
            <td className="px-4 py-3 text-xs text-white">{item.stars?.toLocaleString()}</td>
            <td className="px-4 py-3 text-xs text-gray-500">{item.forks?.toLocaleString()}</td>
            <td className="px-4 py-3 text-xs">{new Date(item.lastCommit).toLocaleDateString()}</td>
            <td className="px-4 py-3 text-right">
              <button onClick={() => { setEditingItem(item); setModalType('repository'); setShowModal(true); }} className="text-[#D4AF37] mr-3"><Edit size={14} /></button>
              <button onClick={() => handleDelete(item.id, 'repository')} className="text-red-600"><Trash2 size={14} /></button>
            </td>
          </tr>
        ), 'repositories', repositories.total);
      case 'tests':
        return renderTable(tests.items, ['Test Suite', 'Pass/Fail', 'Coverage', 'Duration', 'Last Run'], (item) => (
          <tr key={item.id} className="border-b border-gray-900 hover:bg-gray-900/40">
            <td className="px-4 py-3 font-bold text-white">{item.name}</td>
            <td className="px-4 py-3 text-xs">
              <span className={`px-2 py-0.5 rounded-sm uppercase text-[10px] font-bold ${item.passed ? 'bg-green-950 text-green-400' : 'bg-red-950 text-red-400'}`}>
                {item.passed ? 'PASS' : 'FAIL'}
              </span>
            </td>
            <td className="px-4 py-3 text-xs text-white font-bold">{item.coverage}%</td>
            <td className="px-4 py-3 text-xs">{item.duration}s</td>
            <td className="px-4 py-3 text-xs text-gray-500">{new Date(item.lastRun).toLocaleString()}</td>
            <td className="px-4 py-3 text-right">
              <button onClick={() => { setEditingItem(item); setModalType('test'); setShowModal(true); }} className="text-[#D4AF37] mr-3"><Edit size={14} /></button>
              <button onClick={() => handleDelete(item.id, 'test')} className="text-red-600"><Trash2 size={14} /></button>
            </td>
          </tr>
        ), 'tests', tests.total);
      case 'artifacts':
        return renderTable(artifacts.items, ['Artifact', 'Version', 'Size', 'Created', 'Downloads'], (item) => (
          <tr key={item.id} className="border-b border-gray-900 hover:bg-gray-900/40">
            <td className="px-4 py-3 font-bold text-white">{item.name}</td>
            <td className="px-4 py-3 text-xs text-[#D4AF37]">v{item.version}</td>
            <td className="px-4 py-3 text-xs text-white">{item.size} MB</td>
            <td className="px-4 py-3 text-xs text-gray-400">{new Date(item.createdAt).toLocaleDateString()}</td>
            <td className="px-4 py-3 text-xs text-gray-500">{item.downloads?.toLocaleString()}</td>
            <td className="px-4 py-3 text-right">
              <button onClick={() => handleDelete(item.id, 'artifact')} className="text-red-600"><Trash2 size={14} /></button>
            </td>
          </tr>
        ), 'artifacts', artifacts.total);
      case 'deployments':
        return renderTable(deployments.items, ['Environment', 'Version', 'Status', 'Deployed At', 'Duration'], (item) => (
          <tr key={item.id} className="border-b border-gray-900 hover:bg-gray-900/40">
            <td className="px-4 py-3 font-bold text-white uppercase text-xs">{item.environment}</td>
            <td className="px-4 py-3 text-xs text-[#D4AF37]">v{item.version}</td>
            <td className="px-4 py-3 text-xs">
              <span className={`px-2 py-0.5 rounded-sm uppercase text-[10px] ${item.status === 'success' ? 'bg-green-950 text-green-400' : 'bg-red-950 text-red-400'}`}>
                {item.status}
              </span>
            </td>
            ,            <td className="px-4 py-3 text-xs">{new Date(item.deployedAt).toLocaleString()}</td>
            <td className="px-4 py-3 text-xs text-white">{item.duration}s</td>
            <td className="px-4 py-3 text-right">
              <button onClick={() => { setEditingItem(item); setModalType('deployment'); setShowModal(true); }} className="text-[#D4AF37] mr-3"><Edit size={14} /></button>
              <button onClick={() => handleDelete(item.id, 'deployment')} className="text-red-600"><Trash2 size={14} /></button>
            </td>
          </tr>
        ), 'deployments', deployments.total);
      case 'pos':
        return <React.Suspense fallback={<p role="status" style={{ color: '#334155' }}>Loading POS operations workspace…</p>}><POSWorkspace /></React.Suspense>;
      case 'pos-competition':
        return <section aria-labelledby="pos-competition-heading" style={{ background: '#fff', color: '#142b49', border: '1px solid #d8e1f1', borderRadius: 12, padding: 20, overflowX: 'auto' }}>
          <h2 id="pos-competition-heading" style={{ margin: '0 0 6px', color: '#142b49', fontSize: 22 }}>WILSY POS — competitive capability review</h2>
          <p style={{ margin: '0 0 16px', color: '#475569', fontSize: 13 }}>Evidence-based product comparison. “Not yet evidenced” means the current WILSY POS certification does not prove the capability; it is not a claim that no code exists.</p>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13, minWidth: 780 }}>
            <thead><tr style={{ background: '#edf2f8', textAlign: 'left' }}>{['Capability','WILSY POS (certified scope)','Yoco POS','Lightspeed Retail','Shopify POS'].map(x => <th key={x} style={{ padding: 10, borderBottom: '1px solid #cbd5e1' }}>{x}</th>)}</tr></thead>
            <tbody>{[
              ['In-store sale and checkout','Certified sale command with tenant catalogue price/tax snapshot','Orders and payments','In-store checkout, barcode scanning','In-store checkout and payments'],
              ['Inventory deduction','Atomic sale-to-stock deduction certified','Sales decrement stock','Real-time inventory across outlets/channels','Real-time inventory sync'],
              ['Stock receiving / purchasing','Maker-checker procurement receiving certified; broader lifecycle not yet certified','Stock control in Pro','Purchase orders, receiving, suppliers','Inventory management and transfers'],
              ['Multi-location operations','Not yet evidenced in current POS certification','Pro multi-location add-on','Multiple outlets and cross-location stock','Centralized multi-location support'],
              ['Staff and permissions','Authenticated cashier/tenant authorization; advanced staff management not yet evidenced','Staff management and reports','Staff management','Custom staff permissions'],
              ['Reporting and analytics','Sale, shift and immutable closeout evidence; advanced analytics not yet evidenced','Real-time sales, stock and staff reports','Reporting, analytics and location comparison','Reporting and analytics'],
              ['Returns and refunds','Return/refund intent only; no cashier payout or stock-return execution','Refund management','Returns and supplier returns','Refunds, exchanges and inventory sync'],
              ['Omnichannel / online','Not yet evidenced in current POS certification','Orders and appointments; ecommerce/payment tools','Online, in-store, click-and-collect and local delivery','Unified in-store and online commerce'],
              ['Financial execution boundary','Kennel EOS owns payment authorization, execution and settlement','Yoco payment ecosystem','Integrated payment options','Shopify Payments / additional providers'],
            ].map((row) => <tr key={row[0]}>{row.map((cell,i) => <td key={i} style={{ padding: 10, borderBottom: '1px solid #e2e8f0', verticalAlign: 'top', color: i===0 ? '#142b49' : '#334155', fontWeight: i===0 ? 700 : 400 }}>{cell}</td>)}</tr>)}</tbody>
          </table>
          <h3 style={{ color: '#142b49', margin: '20px 0 8px', fontSize: 16 }}>Primary competitive references</h3>
          <ul style={{ color: '#334155', paddingLeft: 20, lineHeight: 1.9 }}>
            <li><a href="https://www.yoco.com/za/point-of-sale/" target="_blank" rel="noreferrer">Yoco POS — South African product and feature overview</a></li>
            <li><a href="https://www.yoco.com/za/pricing/" target="_blank" rel="noreferrer">Yoco plans and pricing</a></li>
            <li><a href="https://www.lightspeedhq.com/pos/retail/features/" target="_blank" rel="noreferrer">Lightspeed Retail — feature catalogue</a></li>
            <li><a href="https://www.lightspeedhq.com/pos/retail/inventory-management-software/" target="_blank" rel="noreferrer">Lightspeed Retail — inventory and supplier workflows</a></li>
            <li><a href="https://www.shopify.com/za/pos/features" target="_blank" rel="noreferrer">Shopify POS — feature catalogue</a></li>
          </ul>
          <p style={{ color: '#64748b', fontSize: 11, marginBottom: 0 }}>Research checked 22 December 2026. Vendor feature descriptions are vendor-published; availability may depend on plan, country, device and payment provider.</p>
        </section>;
      case 'documentation':
        return renderTable(documentation.items, ['Document', 'Version', 'Last Updated', 'Author', 'Status'], (item) => (
          <tr key={item.id} className="border-b border-gray-900 hover:bg-gray-900/40">
            <td className="px-4 py-3 font-bold text-white">{item.title}</td>
            <td className="px-4 py-3 text-xs text-[#D4AF37]">v{item.version}</td>
            <td className="px-4 py-3 text-xs">{new Date(item.updatedAt).toLocaleDateString()}</td>
            <td className="px-4 py-3 text-xs text-gray-400">{item.author}</td>
            <td className="px-4 py-3 text-xs uppercase tracking-wider text-gray-500">{item.status}</td>
            <td className="px-4 py-3 text-right">
              <button onClick={() => { setEditingItem(item); setModalType('doc'); setShowModal(true); }} className="text-[#D4AF37] mr-3"><Edit size={14} /></button>
              <button onClick={() => handleDelete(item.id, 'doc')} className="text-red-600"><Trash2 size={14} /></button>
            </td>
          </tr>
        ), 'documentation', documentation.total);
      default:
        return null;
    }
  };

  if (loading) {
    return <div className={styles.loading} style={{ color: '#D4AF37', fontFamily: 'monospace' }}>[HYDRATING ENGINEERING SUITE...]</div>;
  }

  return (
    <div className={styles.container} style={{ padding: '20px', backgroundColor: '#000', color: '#fff', minHeight: '100vh' }}>
      <div className="flex justify-between items-center mb-6 border-b border-gray-900 pb-4">
        <div>
          <h1 className="text-xl font-black tracking-widest text-[#D4AF37] font-mono">ENGINEERING SUITE</h1>
          <p className="text-[10px] text-gray-500 mt-1 font-mono uppercase tracking-wider">
            CI/CD • Repositories • Testing • Artifacts • Deployments • Documentation
          </p>
        </div>
        <div className="flex gap-3">
          <button onClick={handleExport} className={styles.actionBtnGold} style={{ padding: '6px 12px', fontSize: '0.65rem', fontFamily: 'monospace', fontWeight: 'bold' }}>
            <Download size={12} className="inline mr-1" /> EXPORT_CSV
          </button>
          <button
            onClick={() => {
              setEditingItem(null);
              setModalType(TAB_TO_MODAL_MAP[activeTab] || 'pipeline');
              setShowModal(true);
            }}
            className={styles.actionBtnGold}
            style={{ padding: '6px 12px', fontSize: '0.65rem', fontFamily: 'monospace', fontWeight: 'bold' }}
          >
            <Plus size={12} className="inline mr-1" /> INSTANTIATE_{TAB_TO_LABEL_MAP[activeTab] || 'PIPELINE'}
          </button>
        </div>
      </div>

      {/* Metrics Banner */}
      {activeTab !== 'pos' && activeTab !== 'pos-competition' && <div className="grid grid-cols-3 gap-4 mb-6 font-mono border-b border-gray-900 pb-6">
        <div className="bg-black border border-gray-900 p-4">
          <div className="text-[10px] text-gray-500 uppercase tracking-widest">PIPELINE SUCCESS RATE</div>
          <div className="text-sm font-semibold text-amber-300 mt-1" role="status">Unavailable — source observation required</div>
        </div>
        <div className="bg-black border border-gray-900 p-4">
          <div className="text-[10px] text-gray-500 uppercase tracking-widest">AVG DEPLOY TIME (MIN)</div>
          <div className="text-sm font-semibold text-amber-300 mt-1" role="status">Unavailable — source observation required</div>
        </div>
        <div className="bg-black border border-gray-900 p-4">
          <div className="text-[10px] text-gray-500 uppercase tracking-widest">TEST COVERAGE</div>
          <div className="text-sm font-semibold text-amber-300 mt-1" role="status">Unavailable — source observation required</div>
        </div>
      </div>}

      {/* Tabs */}
      <div className="flex flex-wrap gap-1 border-b border-gray-900 mb-6 font-mono">
        {[
          { id: 'pipelines', label: 'PIPELINES', icon: <GitBranch size={12} /> },
          { id: 'repositories', label: 'REPOSITORIES', icon: <GitBranch size={12} /> },
          { id: 'tests', label: 'TESTS', icon: <TestTube size={12} /> },
          { id: 'artifacts', label: 'ARTIFACTS', icon: <Package size={12} /> },
          { id: 'deployments', label: 'DEPLOYMENTS', icon: <CloudUpload size={12} /> },
          { id: 'documentation', label: 'DOCS', icon: <BookOpen size={12} /> },
          { id: 'pos', label: 'POS OPERATIONS', icon: <Package size={12} /> },
          { id: 'pos-competition', label: 'POS COMPETITIVE REVIEW', icon: <Search size={12} /> }
        ].map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`${styles.navItem} ${activeTab === tab.id ? styles.navItemActive : ''} text-[10px] font-bold uppercase flex items-center gap-1 px-4 py-2`}
          >
            {tab.icon} {tab.label}
          </button>
        ))}
      </div>

      {activeTab === 'pipelines' && (
        <div className="relative mb-6">
          <Search size={14} className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-600" />
          <input
            type="text"
            placeholder="QUERY PIPELINES..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="bg-black text-white border border-gray-900 rounded-none pl-9 pr-4 py-2 text-xs w-80 font-mono tracking-widest"
          />
        </div>
      )}

      {renderContent()}

      {/* Telemetry Stream */}
      {activeTab !== 'pos' && activeTab !== 'pos-competition' && <div className="mt-12 border-t border-gray-900 pt-6">
        <h3 className="text-xs font-bold text-[#D4AF37] mb-3 flex items-center gap-2 font-mono tracking-widest">
          <RefreshCw size={12} className="animate-spin-slow" /> ENGINEERING TELEMETRY STREAM
        </h3>
        <div className="space-y-2 max-h-40 overflow-y-auto font-mono">
          {engineeringActivities.length === 0 && (
            <div className="text-[10px] text-gray-600">ENG_STREAM_AWAITING_MUTATIONS...</div>
          )}
          {engineeringActivities.map((act, idx) => (
            <div key={idx} className="text-[11px] text-gray-400 border-l border-[#D4AF37] pl-3 py-1">
              {act.timestamp ? new Date(act.timestamp).toLocaleTimeString() : 'EXEC_NOW'} // {act.eventType} //{' '}
              {act.message || 'TRANSACTION_COMMITTED'}
            </div>
          ))}
        </div>
      </div>}

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/90 flex items-center justify-center z-50 font-mono">
          <div className="bg-black border border-gray-900 p-6 w-96 rounded-none">
            <h2 className="text-sm font-bold mb-4 text-[#D4AF37] uppercase tracking-widest">
              STATE_MUTATION // {modalType.toUpperCase()}
            </h2>
            <p className="text-[11px] text-gray-500 mb-6 uppercase">Awaiting payload.</p>
            <div className="flex justify-end gap-2 text-xs">
              <button onClick={() => setShowModal(false)} className="px-4 py-2 bg-gray-900 text-gray-400 border border-gray-800 rounded-none">
                ABORT
              </button>
              <button onClick={() => handleSave({})} className="px-4 py-2 bg-[#D4AF37] text-black font-bold rounded-none">
                COMMIT
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default EngineeringDashboard;

/*
 * ARTIFACT: EngineeringDashboard.jsx
 * VERSION: 1.4.0-SOURCE-OBSERVATION-ONLY
 * AUTHORITY BOUNDARY: Legacy UI cannot authorize release, deployment or CI truth.
 * TENANT POSTURE: Existing tenant context and service calls remain unchanged.
 * FAIL-CLOSED POSTURE: Metrics without a canonical observation are unavailable.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
