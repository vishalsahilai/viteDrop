"use client";
import { useEffect, useState, type ReactNode } from "react";
import Link from "next/link";
import {
  animate,
  motion,
  useMotionValue,
  useReducedMotion,
  useTransform,
} from "framer-motion";
import {
  Activity,
  ArrowUpRight,
  Building2,
  CheckCircle2,
  Clock3,
  Droplet,
  HeartHandshake,
  ShieldCheck,
  Siren,
  Users,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  PieChart,
  Pie,
  Cell,
} from "recharts";
import { useQuery } from "@tanstack/react-query";
import { get, errorMessage } from "@/lib/api";
import { Button } from "./ui/button";
export const bloodGroups = ["O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"];
export function Count({ value }: { value: number }) {
  const count = useMotionValue(0);
  const rounded = useTransform(count, (v) => Math.round(v).toLocaleString());
  const reduced = useReducedMotion();
  useEffect(() => {
    const playback = animate(count, value, {
      duration: reduced ? 0 : 1.05,
      ease: "easeOut",
    });
    return () => playback.stop();
  }, [count, value, reduced]);
  return <motion.span>{rounded}</motion.span>;
}
export function Status({ value }: { value: unknown }) {
  return (
    <span className={`status-pill status-${String(value).toLowerCase()}`}>
      {String(value).replaceAll("_", " ")}
    </span>
  );
}
export function Metric({
  label,
  value,
  icon,
  color = "red",
}: {
  label: string;
  value: number | string;
  icon: ReactNode;
  color?: string;
}) {
  return (
    <motion.article
      className={`panel metric-card metric-${color}`}
      whileHover={{ y: -4 }}
    >
      <div className="metric-top">
        <span>{label}</span>
        <span className="metric-icon">{icon}</span>
      </div>
      <strong>
        {typeof value === "number" ? <Count value={value} /> : value}
      </strong>
      <small>Live community data</small>
    </motion.article>
  );
}
export function Compatibility() {
  const [group, setGroup] = useState("A+");
  const q = useQuery({
    queryKey: ["compatibility", group],
    queryFn: () =>
      get<{ donor_groups: string[]; disclaimer: string }>(
        `/matching/compatible-groups/${encodeURIComponent(group)}`,
      ),
  });
  return (
    <section className="panel compatibility-panel">
      <div className="section-top">
        <div>
          <span className="portal-eyebrow">THE RIGHT CONNECTION</span>
          <h2>Blood compatibility explorer</h2>
          <p>
            Select a recipient group to discover compatible red-cell donors.
          </p>
        </div>
        <span className="icon-tile">
          <Droplet />
        </span>
      </div>
      <div
        className="blood-selector"
        role="group"
        aria-label="Recipient blood group"
      >
        {bloodGroups.map((g) => (
          <button
            key={g}
            aria-pressed={g === group}
            onClick={() => setGroup(g)}
            className={g === group ? "selected" : ""}
          >
            {g}
          </button>
        ))}
      </div>
      <div className="compatibility-summary">
        <span>
          Recipient blood group<strong>{group}</strong>
        </span>
        <span>
          Compatible groups
          <strong className="green">
            {q.data ? `${q.data.donor_groups.length} of 8` : "…"}
          </strong>
        </span>
      </div>
      {q.error ? (
        <p role="alert">{errorMessage(q.error)}</p>
      ) : (
        <div className="compatibility-grid">
          {bloodGroups.map((g, i) => {
            const match = q.data?.donor_groups.includes(g);
            return (
              <motion.div
                key={`${group}-${g}`}
                initial={{ opacity: 0, scale: 0.96 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: i * 0.025 }}
                className={`compatibility-tile ${q.data ? (match ? "compatible" : "no-match") : "pending"}`}
              >
                <Droplet size={24} />
                <strong>{g}</strong>
                <small>
                  {q.isPending
                    ? "Checking…"
                    : match
                      ? "Compatible"
                      : "No match"}
                </small>
              </motion.div>
            );
          })}
        </div>
      )}
      <p className="medical-note">
        {q.data?.disclaimer ||
          "Preliminary red-cell matching only. Hospital screening and crossmatching are required."}
      </p>
    </section>
  );
}
export function ProgressTracker({
  required,
  received,
  accepted,
  status,
}: {
  required: number;
  received: number;
  accepted: number;
  status: string;
}) {
  const percent = required ? Math.min(100, (received / required) * 100) : 0;
  return (
    <section className="panel progress-panel">
      <div className="section-top">
        <div>
          <span className="portal-eyebrow">EVERY UNIT MAKES A DIFFERENCE</span>
          <h2>Blood units progress</h2>
        </div>
        <Status value={status} />
      </div>
      <div className="progress-head">
        <strong>
          <Count value={received} /> <span>/ {required} units</span>
        </strong>
        <b>{Math.round(percent)}%</b>
      </div>
      <div
        className="progress-track"
        role="progressbar"
        aria-label="Confirmed blood units"
        aria-valuenow={received}
        aria-valuemin={0}
        aria-valuemax={required}
      >
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${percent}%` }}
          transition={{ duration: 1.2, ease: "easeOut" }}
        />
      </div>
      <div className="progress-footer">
        <span>{Math.max(0, required - received)} units remaining</span>
        <span>{accepted} donor commitments</span>
      </div>
      <div className="tracking-steps">
        {[
          ["Submitted", true],
          ["Donor found", accepted > 0],
          ["Donation confirmed", received > 0],
          ["Fulfilled", percent >= 100],
        ].map(([label, done]) => (
          <span className={done ? "complete" : ""} key={String(label)}>
            <CheckCircle2 size={17} />
            {label}
          </span>
        ))}
      </div>
      <p className="medical-note">
        Only actual confirmed donations count toward progress. Donor acceptance
        is a commitment.
      </p>
    </section>
  );
}
export type OverviewStats = {
  donors: { total: number; available: number };
  hospitals: { total: number; pending: number; verified: number };
  requests: {
    total: number;
    pending: number;
    fulfilled: number;
    critical_active: number;
  };
  donations: { units: number };
  availability_by_blood_group: {
    blood_group: string;
    available: number;
    unavailable: number;
  }[];
  requests_by_status: { status: string; count: number }[];
  recent_requests: {
    id: string;
    hospital_name: string;
    blood_group: string;
    urgency: string;
    status: string;
    city: string;
  }[];
};
const colors = ["#f59e0b", "#fb7185", "#22c55e", "#64748b"];
export function AdminOverview() {
  const reduced = useReducedMotion();
  const q = useQuery({
    queryKey: ["admin-stats"],
    queryFn: () => get<OverviewStats>("/admin/stats"),
    refetchInterval: 30000,
  });
  if (q.error)
    return (
      <section className="panel">
        <p role="alert">{errorMessage(q.error)}</p>
        <Button onClick={() => q.refetch()}>Retry</Button>
      </section>
    );
  if (!q.data)
    return (
      <div className="dashboard-skeleton" role="status">
        Loading your dashboard…
      </div>
    );
  const d = q.data;
  return (
    <>
      <div className="overview-intro">
        <div>
          <span className="portal-eyebrow">YOUR COMMUNITY AT A GLANCE</span>
          <h2>Dashboard overview</h2>
          <p>Monitor donor availability and keep emergency care moving.</p>
        </div>
        <span className="live-indicator">
          <i />
          Live overview
        </span>
      </div>
      <div className="admin-metrics">
        <Metric
          label="Total donors"
          value={d.donors.total}
          icon={<Users />}
          color="blue"
        />
        <Metric
          label="Available donors"
          value={d.donors.available}
          icon={<HeartHandshake />}
          color="green"
        />
        <Metric
          label="Total requests"
          value={d.requests.total}
          icon={<Activity />}
          color="purple"
        />
        <Metric
          label="Pending requests"
          value={d.requests.pending}
          icon={<Clock3 />}
          color="amber"
        />
        <Metric
          label="Fulfilled requests"
          value={d.requests.fulfilled}
          icon={<CheckCircle2 />}
          color="green"
        />
        <Metric
          label="Critical pending"
          value={d.requests.critical_active}
          icon={<Siren />}
        />
      </div>
      <div className="analytics-grid">
        <section className="panel">
          <div className="section-top">
            <div>
              <h2>Available donors by blood group</h2>
              <p>Willing to help, ready to connect.</p>
            </div>
            <Droplet className="accent-icon" />
          </div>
          <div className="portal-chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={d.availability_by_blood_group}
                margin={{ top: 20, right: 0, left: -25, bottom: 0 }}
              >
                <CartesianGrid stroke="var(--theme-border)" vertical={false} />
                <XAxis
                  dataKey="blood_group"
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: "var(--theme-muted)", fontSize: 12 }}
                />
                <YAxis
                  allowDecimals={false}
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: "var(--theme-soft)", fontSize: 12 }}
                />
                <Tooltip
                  cursor={{ fill: "#ffffff05" }}
                  contentStyle={{
                    background: "var(--theme-surface)",
                    border: "1px solid var(--theme-border)",
                    borderRadius: 12,
                    color: "var(--theme-strong)",
                  }}
                />
                <Bar
                  dataKey="available"
                  name="Available donors"
                  fill="#ef4444"
                  radius={[6, 6, 0, 0]}
                  maxBarSize={40}
                  isAnimationActive={!reduced}
                  animationDuration={1100}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
        <section className="panel">
          <h2>Request distribution</h2>
          <p>The status of every connection.</p>
          <div className="donut-wrap">
            <div className="portal-chart">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Tooltip
                    contentStyle={{
                      background: "var(--theme-surface)",
                      border: "1px solid var(--theme-border)",
                      borderRadius: 12,
                      color: "var(--theme-strong)",
                    }}
                  />
                  <Pie
                    data={d.requests_by_status}
                    dataKey="count"
                    nameKey="status"
                    innerRadius="64%"
                    outerRadius="88%"
                    paddingAngle={4}
                    stroke="none"
                    isAnimationActive={!reduced}
                    animationDuration={1200}
                  >
                    {d.requests_by_status.map((s, i) => (
                      <Cell key={s.status} fill={colors[i]} />
                    ))}
                  </Pie>
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="donut-total">
              <strong>
                <Count value={d.requests.total} />
              </strong>
              <small>Requests</small>
            </div>
          </div>
          <div className="chart-legend">
            {d.requests_by_status.map((s, i) => (
              <div key={s.status}>
                <span>
                  <i style={{ background: colors[i] }} />
                  {s.status.replaceAll("_", " ")}
                </span>
                <b>{s.count}</b>
              </div>
            ))}
          </div>
        </section>
      </div>
      <section className="panel">
        <div className="section-top">
          <div>
            <h2>Hospital network</h2>
            <p>
              {d.hospitals.verified} verified hospitals · {d.hospitals.pending}{" "}
              awaiting review
            </p>
          </div>
          <Building2 className="accent-icon" />
        </div>
        <div className="network-strip">
          <span>
            <ShieldCheck size={18} />
            Verified hospital coordination
          </span>
          <span>
            <Droplet size={18} />
            {d.donations.units} confirmed units donated
          </span>
        </div>
      </section>
      <section className="panel">
        <div className="section-top">
          <h2>Recent emergency requests</h2>
          <Link href="/requests" className="text-link">
            View all <ArrowUpRight size={15} />
          </Link>
        </div>
        <div className="request-table">
          <div className="request-table-heading">
            <span>Hospital</span>
            <span>Blood</span>
            <span>Priority</span>
            <span>Status</span>
            <span />
          </div>
          {d.recent_requests.length === 0 ? (
            <p>No requests yet.</p>
          ) : (
            d.recent_requests.map((r) => (
              <Link
                className="request-table-row"
                href={`/requests/${r.id}`}
                key={r.id}
              >
                <span>
                  <strong>{r.hospital_name}</strong>
                  <small>{r.city}</small>
                </span>
                <b className="blood-label">{r.blood_group}</b>
                <Status value={r.urgency} />
                <Status value={r.status} />
                <ArrowUpRight size={17} />
              </Link>
            ))
          )}
        </div>
      </section>
      <Compatibility />
    </>
  );
}
