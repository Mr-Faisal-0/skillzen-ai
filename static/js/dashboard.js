/**
 * SkillZen AI v2.0 - Analytics Dashboard Controller
 */

class DashboardController {
  constructor() {
    this.stats = null;
    this.timeRange = 30;
    this.init();
  }

  async init() {
    await Promise.all([
      this.loadPlatformStats(),
      this.loadSkillTrends(),
      this.loadSkillGapMarket(),
      this.loadTimelineData(),
    ]);
    this.setupEventListeners();
    window.addEventListener('skillzen:themechange', () => {
      this.loadTimelineData();
      this.loadSkillGapMarket();
    });
  }

  async loadPlatformStats() {
    try {
      const data = await window.api.getPlatformStats();
      this.stats = data;
      this.renderKPICards(data);
    } catch (error) {
      window.SkillZenUI.toast('Failed to load platform statistics', 'error');
    }
  }

  _formatDelta(val, suffix = '%') {
    const num = Number(val || 0);
    const sign = num > 0 ? '+' : '';
    return {
      text: `${sign}${num}${suffix}`,
      type: num > 0 ? 'positive' : num < 0 ? 'negative' : 'neutral',
      icon: num > 0 ? 'fa-arrow-up' : num < 0 ? 'fa-arrow-down' : 'fa-minus',
    };
  }

  renderKPICards(stats) {
    const container = document.getElementById('kpi-container');
    if (!container) return;
    const deltas = stats.deltas || {};

    const kpiData = [
      {
        icon: 'fas fa-users',
        raw: stats.total_students || 0,
        suffix: '',
        decimals: 0,
        label: 'Registered Students',
        delta: this._formatDelta(deltas.students),
      },
      {
        icon: 'fas fa-building',
        raw: stats.total_companies || 0,
        suffix: '',
        decimals: 0,
        label: 'Active VTU Companies',
        delta: this._formatDelta(deltas.companies),
      },
      {
        icon: 'fas fa-file-alt',
        raw: stats.total_applications || 0,
        suffix: '',
        decimals: 0,
        label: 'Tracked Applications',
        delta: this._formatDelta(deltas.applications),
      },
      {
        icon: 'fas fa-check-circle',
        raw: stats.successful_placements || 0,
        suffix: '',
        decimals: 0,
        label: 'Accepted Placements',
        delta: { text: `${stats.success_rate || 0}% rate`, type: 'positive', icon: 'fa-award' },
      },
      {
        icon: 'fas fa-chart-line',
        raw: stats.avg_match_score || 0,
        suffix: '%',
        decimals: 1,
        label: 'Avg Match Score',
        delta: this._formatDelta(deltas.match_score, ' pts'),
      },
      {
        icon: 'fas fa-user-check',
        raw: stats.avg_profile_completeness || 0,
        suffix: '%',
        decimals: 1,
        label: 'Profile Completeness',
        delta: this._formatDelta(deltas.completeness, ' pts'),
      },
    ];

    container.innerHTML = kpiData
      .map(
        (kpi, idx) => `
      <div class="kpi-card dashboard-animate">
        <div class="kpi-header">
          <div class="kpi-icon"><i class="${kpi.icon}"></i></div>
          <div class="kpi-change ${kpi.delta.type}">
            <i class="fas ${kpi.delta.icon}"></i>
            ${kpi.delta.text}
          </div>
        </div>
        <div class="kpi-body">
          <div class="kpi-value" id="kpi-val-${idx}">0</div>
          <div class="kpi-label">${kpi.label}</div>
        </div>
      </div>
    `
      )
      .join('');

    kpiData.forEach((kpi, idx) => {
      window.SkillZenUI.animateValue(
        document.getElementById(`kpi-val-${idx}`),
        kpi.raw,
        kpi.suffix,
        kpi.decimals
      );
    });
  }

  async loadSkillTrends() {
    try {
      const data = await window.api.getTrendingSkills();
      this.renderSkillTrends(data.skills || []);
    } catch (_) {
      // ignore
    }
  }

  async loadSkillGapMarket() {
    try {
      const data = await window.api.getSkillGapSummary();
      this.renderDemandSupplyChart(data.skills || []);
    } catch (_) {
      // ignore
    }
  }

  renderSkillTrends(skills) {
    const container = document.getElementById('skill-trends-container');
    if (!container) return;
    const { escapeHtml } = window.SkillZenUI;

    if (!skills.length) {
      container.innerHTML = '<p style="color: var(--text-muted);">No skill trends available yet.</p>';
      return;
    }

    container.innerHTML = skills
      .slice(0, 12)
      .map((skill) => {
        const growth = Number(skill.growth_rate ?? skill.growth ?? 0);
        const status = skill.trend_status || skill.status || 'stable';
        return `
      <a href="/learning-paths?skill=${encodeURIComponent(skill.name)}" class="trend-item stagger-item" style="text-decoration: none; display: block;">
        <div class="trend-header">
          <div class="trend-name">${escapeHtml(skill.name)}</div>
          <span class="trend-badge ${escapeHtml(status)}">${escapeHtml(status)}</span>
        </div>
        <div class="trend-stats">
          <div class="trend-stat">
            <div class="trend-stat-value">${skill.demand_count ?? skill.demand ?? 0}</div>
            <div class="trend-stat-label">Demand</div>
          </div>
          <div class="trend-stat">
            <div class="trend-stat-value">${skill.student_count ?? skill.students ?? 0}</div>
            <div class="trend-stat-label">Students</div>
          </div>
        </div>
        <div class="trend-growth ${growth >= 0 ? 'positive' : 'negative'}">
          <i class="fas fa-arrow-${growth >= 0 ? 'up' : 'down'}"></i>
          ${Math.abs(growth).toFixed(1)}%
        </div>
      </a>
    `;
      })
      .join('');
  }

  renderDemandSupplyChart(skills) {
    if (!skills.length || !window.chartManager) return;
    const top = skills.slice(0, 8);
    window.chartManager.createBarChart('top-skills-chart', {
      labels: top.map((s) => s.name),
      datasets: [
        {
          label: 'Company Demand',
          data: top.map((s) => s.demand),
          backgroundColor: '#a78bfa',
          borderRadius: 8,
        },
        {
          label: 'Student Supply',
          data: top.map((s) => s.supply),
          backgroundColor: '#4facfe',
          borderRadius: 8,
        },
      ],
    });
  }

  async loadTimelineData() {
    try {
      const data = await window.api.getTimeline(this.timeRange);
      this.renderTimelineChart(data.timeline || []);
    } catch (_) {
      // ignore
    }
  }

  renderTimelineChart(timeline) {
    if (!timeline.length || !window.chartManager) return;
    const labels = timeline.map((t) =>
      new Date(t.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
    );
    window.chartManager.createLineChart('timeline-chart', {
      labels,
      datasets: [
        {
          label: 'Students',
          data: timeline.map((t) => t.students),
          borderColor: '#a78bfa',
          backgroundColor: 'rgba(167, 139, 250, 0.14)',
          fill: true,
          tension: 0.35,
        },
        {
          label: 'Applications',
          data: timeline.map((t) => t.applications),
          borderColor: '#4facfe',
          backgroundColor: 'rgba(79, 172, 254, 0.14)',
          fill: true,
          tension: 0.35,
        },
        {
          label: 'Placements',
          data: timeline.map((t) => t.placements),
          borderColor: '#34d399',
          backgroundColor: 'rgba(52, 211, 153, 0.14)',
          fill: true,
          tension: 0.35,
        },
      ],
    });
  }

  setupEventListeners() {
    const select = document.getElementById('time-range-select');
    document.querySelectorAll('.chart-filter-btn').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        const days = parseInt(e.currentTarget.dataset.range, 10);
        this.changeTimeRange(days);
        if (select) select.value = String(days);
      });
    });

    if (select) {
      select.addEventListener('change', (e) => {
        const days = parseInt(e.target.value, 10);
        this.changeTimeRange(days);
      });
    }
  }

  async changeTimeRange(days) {
    this.timeRange = days;
    document.querySelectorAll('.chart-filter-btn').forEach((b) => {
      b.classList.toggle('active', parseInt(b.dataset.range, 10) === days);
    });
    await this.loadTimelineData();
  }
}

document.addEventListener('DOMContentLoaded', () => {
  if (document.getElementById('kpi-container')) {
    window.dashboardController = new DashboardController();
  }
});
