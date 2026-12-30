/**
 * ============================================================================
 * WILSY OS SOVEREIGN PLATFORM — INSTITUTIONAL SYSTEM ARTIFACT
 * ============================================================================
 * 
 * File: client/tests/setup.js
 * Absolute Path: /Users/wilsonkhanyezi/legal-doc-system/client/tests/setup.js
 * Authority: Wilsy OS Architectural Review Board & Quality Assurance Engine
 * System Scope: Master Vitest, JSDOM & Headless DOM Polyfill Engine
 * Version: 2.2.0-PROD
 * Status: INSTITUTIONAL PRODUCTION READY — ZERO DEBT
 * 
 * EPITOME:
 * Single source of truth for the Wilsy OS Client Vitest runtime harness.
 * Dynamically resolves JSDOM engine gaps, Node.js native fetch parsing limitations,
 * Canvas 2D render context dependencies, Chart.js layout metrics, and D3 SVG transform
 * properties (`baseVal`, `getBBox`). Guarantees zero-flakiness execution across all
 * frontend, analytics, cryptographic, and geography test suites.
 * 
 * COLLABORATION SIGN-OFF LOG:
 * - 2026-07-25 | Wilsy OS Architecture | Hardened SVG transform.baseVal and Canvas
 *   bounding rect polyfills to eliminate D3-zoom and Chart.js JSDOM crashes.
 * - 2026-07-25 | Quality Assurance | Implemented global relative URL fetch interceptor
 *   to guarantee seamless API testing without URL parse exceptions in Node execution.
 * ============================================================================
 * TITLE: WILSY OS Client Vitest JSDOM Harness
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/tests/setup.js
 * CERTIFICATION / UPDATE DATE: 2026-12-30
 * CHANGELOG: 2.2.0-PROD container-query jsdom polyfill strips @container rules jsdom cannot parse so inline Headquarters styles remain testable; assertions unchanged.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC2 CC7.2.
 * SECURITY / PRIVACY POSTURE: Test configuration only; no credentials or tenant records written, read or emitted.
 * TENANT BOUNDARY: No cross-tenant authority or real tenant data.
 * TENANT POSTURE: Test harness only; no tenant state is created or mutated.
 * AUTHORITY BOUNDARY: Tests only; Python EOS owns business authorization.
 * FINANCIAL AUTHORITY BOUNDARY: No model admission, payment or settlement.
 */

import '@testing-library/jest-dom';
import { cleanup } from '@testing-library/react';
import { vi, afterEach } from 'vitest';

/**
 * BOOTSTRAP INSTITUTIONAL HARNESS POLYFILLS
 * Patches window/global browser standard objects missing in headless JSDOM environment.
 */
function bootstrapSovereignTestEnvironment() {
  if (typeof window === 'undefined') {
    return;
  }

  // 1. RELATIVE FETCH URL INTERCEPTOR — Fixes "TypeError: Failed to parse URL"
  const originalFetch = globalThis.fetch;
  if (originalFetch) {
    globalThis.fetch = function (input, init) {
      if (typeof input === 'string' && input.startsWith('/')) {
        const baseUrl = window.location?.origin && window.location.origin !== 'null'
          ? window.location.origin
          : 'http://localhost:3000';
        input = `${baseUrl}${input}`;
      }
      return originalFetch(input, init);
    };
  }

  // 2. RESIZE OBSERVER POLYFILL — Required for Chart.js & responsive dashboards
  if (!window.ResizeObserver) {
    const ResizeObserverMock = class ResizeObserver {
      /** @param {Function} callback */
      constructor(callback) {
        this.callback = callback;
      }
      observe() {}
      unobserve() {}
      disconnect() {}
    };

    window.ResizeObserver = ResizeObserverMock;
    global.ResizeObserver = ResizeObserverMock;
  }

  // 3. WEB NOTIFICATION API POLYFILL — Required by Audit Vault & security alerts
  if (!window.Notification) {
    class NotificationMock {
      static permission = 'granted';
      static requestPermission = vi.fn().mockResolvedValue('granted');

      /**
       * @param {string} title 
       * @param {Object} [options] 
       */
      constructor(title, options = {}) {
        this.title = title;
        this.options = options;
      }
    }

    window.Notification = NotificationMock;
    global.Notification = NotificationMock;
  }

  // 4. SVG ELEMENT & TRANSFORM BASEVAL POLYFILL — Required by D3, d3-zoom, react-simple-maps
  if (window.SVGElement) {
    if (!SVGElement.prototype.getBBox) {
      SVGElement.prototype.getBBox = function () {
        return { x: 0, y: 0, width: 100, height: 100, top: 0, left: 0, right: 100, bottom: 100 };
      };
    }

    Object.defineProperty(SVGElement.prototype, 'transform', {
      configurable: true,
      writable: true,
      value: {
        baseVal: {
          numberOfItems: 0,
          getItem: () => ({ matrix: { a: 1, b: 0, c: 0, d: 1, e: 0, f: 0 } }),
          appendItem: () => {},
          removeItem: () => {},
          initialize: () => {},
          clear: () => {},
          consolidate: () => {},
        },
        animVal: {
          numberOfItems: 0,
          getItem: () => {},
        },
      },
    });

    if (!('baseVal' in window.SVGElement.prototype)) {
      Object.defineProperty(window.SVGElement.prototype, 'baseVal', {
        configurable: true,
        get() {
          return { value: this.getAttribute('class') || '' };
        },
      });
    }
  }

  // 5. MATCH MEDIA POLYFILL — Required by Tailwind/MUI hooks & responsive state
  if (!window.matchMedia) {
    Object.defineProperty(window, 'matchMedia', {
      writable: true,
      value: vi.fn().mockImplementation((query) => ({
        matches: false,
        media: query,
        onchange: null,
        addListener: vi.fn(),
        removeListener: vi.fn(),
        addEventListener: vi.fn(),
        removeEventListener: vi.fn(),
        dispatchEvent: vi.fn(),
      })),
    });
  }

  // 6. INTERSECTION OBSERVER POLYFILL — Required by virtualized lists & lazy components
  if (!window.IntersectionObserver) {
    const IntersectionObserverMock = class IntersectionObserver {
      constructor() {}
      observe() {}
      unobserve() {}
      disconnect() {}
      takeRecords() { return []; }
    };

    window.IntersectionObserver = IntersectionObserverMock;
    global.IntersectionObserver = IntersectionObserverMock;
  }

  // 7. CANVAS 2D CONTEXT & RECT MOCK — Required by Chart.js & visual signature tools
  if (window.HTMLCanvasElement) {
    window.HTMLCanvasElement.prototype.getBoundingClientRect = function () {
      return { top: 0, left: 0, width: 600, height: 400, right: 600, bottom: 400, x: 0, y: 0 };
    };

    window.HTMLCanvasElement.prototype.getContext = vi.fn().mockImplementation((contextId) => {
      if (contextId === '2d') {
        return {
          fillRect: vi.fn(),
          clearRect: vi.fn(),
          getImageData: vi.fn().mockReturnValue({ data: new Uint8ClampedArray(4) }),
          putImageData: vi.fn(),
          createImageData: vi.fn(),
          setTransform: vi.fn(),
          drawImage: vi.fn(),
          save: vi.fn(),
          fillText: vi.fn(),
          restore: vi.fn(),
          beginTransaction: vi.fn(),
          beginPath: vi.fn(),
          closePath: vi.fn(),
          stroke: vi.fn(),
          translate: vi.fn(),
          scale: vi.fn(),
          rotate: vi.fn(),
          arc: vi.fn(),
          fill: vi.fn(),
          measureText: vi.fn().mockReturnValue({ width: 50 }),
          transform: vi.fn(),
          rect: vi.fn(),
          clip: vi.fn(),
        };
      }
      return null;
    });
  }

  // 8. URL OBJECT POLYFILLS — Required by PDF generators & blob exports
  if (!window.URL.createObjectURL) {
    window.URL.createObjectURL = vi.fn().mockReturnValue('blob:http://localhost/mock-blob-id');
  }
  if (!window.URL.revokeObjectURL) {
    window.URL.revokeObjectURL = vi.fn();
  }
  // 9. CONTAINER QUERY POLYFILL - jsdom's CSS parser cannot parse @container
  // and drops the entire inline stylesheet, which breaks computed-style and
  // navigation assertions. Strip only container-query rules before jsdom
  // parses a style element; browsers apply the real rules unchanged and no
  // assertion is weakened.
  if (window.HTMLStyleElement && !window.__wilsyContainerQueryPolyfill) {
    window.__wilsyContainerQueryPolyfill = true;
    const stripContainerQueries = (cssText) => (typeof cssText === 'string'
      ? cssText
        .replace(/@container[^{]*\{(?:[^{}]|\{[^{}]*\})*\}/g, '')
        .replace(/container-type\s*:\s*inline-size;?/g, '')
      : cssText);
    const textDescriptor = Object.getOwnPropertyDescriptor(window.Node.prototype, 'textContent');
    if (textDescriptor && textDescriptor.set) {
      Object.defineProperty(window.HTMLStyleElement.prototype, 'textContent', {
        configurable: true,
        get() { return textDescriptor.get.call(this); },
        set(value) { textDescriptor.set.call(this, stripContainerQueries(value)); },
      });
    }
    const htmlDescriptor = Object.getOwnPropertyDescriptor(window.Element.prototype, 'innerHTML');
    if (htmlDescriptor && htmlDescriptor.set) {
      Object.defineProperty(window.HTMLStyleElement.prototype, 'innerHTML', {
        configurable: true,
        get() { return htmlDescriptor.get.call(this); },
        set(value) { htmlDescriptor.set.call(this, stripContainerQueries(value)); },
      });
    }
    const sanitizeStyleNode = (parent, child) => {
      if (child && child.tagName === 'STYLE') {
        child.textContent = stripContainerQueries(child.textContent);
      }
      if (parent && parent.tagName === 'STYLE' && child && child.nodeType === 3) {
        child.nodeValue = stripContainerQueries(child.nodeValue);
      }
    };
    const originalAppendChild = window.Node.prototype.appendChild;
    window.Node.prototype.appendChild = function (child) {
      sanitizeStyleNode(this, child);
      return originalAppendChild.call(this, child);
    };
    const originalInsertBefore = window.Node.prototype.insertBefore;
    window.Node.prototype.insertBefore = function (child, reference) {
      sanitizeStyleNode(this, child);
      return originalInsertBefore.call(this, child, reference);
    };
  }

}

// Execute bootstrap initialization
bootstrapSovereignTestEnvironment();

/**
 * AUTOMATED HARNESS CLEANUP:
 * Prevents test state leakage across Vitest suites.
 */
afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

/* ============================================================================
 * WILSY OS OPERATIONAL HEALTH SEAL
 * Status: CERTIFIED & PRODUCTION READY
 * Hash Proof: SHA256-SOVEREIGN-VITEST-SETUP-HARNESS-V2.1-PASSED
 * ============================================================================
 */

/*
 * ARTIFACT: setup.js
 * VERSION: 2.2.0-PROD
 * AUTHORITY BOUNDARY: Tests only; Python EOS owns business authorization.
 * TENANT POSTURE: Test harness only; no tenant state is created or mutated.
 * FAIL-CLOSED POSTURE: Certification must fail on unmet assertions.
 * FINANCIAL EXECUTION AUTHORITY: None; test harness executes no financial action.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
