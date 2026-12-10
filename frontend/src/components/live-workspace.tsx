"use client";
import { ThemeToggle } from "./theme-toggle";
import { useEffect, useState, type ReactNode } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  QueryClient,
  QueryClientProvider,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";
import {
  MessageCircle,
  X,
  Send,
  Bell,
  LogOut,
  Droplet,
  LayoutDashboard,
  Users,
  Building2,
  Search as SearchIcon,
  Plus,
  ClipboardList,
  UserRound,
  HeartHandshake,
  Activity,
  ShieldCheck,
  ArrowUpRight,
  CheckCircle2,
} from "lucide-react";
import { motion } from "framer-motion";
import {
  AdminOverview,
  Compatibility,
  ProgressTracker,
  Metric,
  Status,
} from "./portal-widgets";
import Markdown from "react-markdown";
import { api, get, restore, useSession, home, errorMessage } from "@/lib/api";
import { Button } from "./ui/button";
type Row = { id: string; [key: string]: unknown };
type Page = { items: Row[]; total: number; total_pages: number };
const groups = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"];
const titles: Record<string, string> = {
  dashboard: "Donor Dashboard",
  profile: "Donor Profile",
  search: "Find Compatible Donors",
  new: "Create Blood Request",
  requests: "Blood Requests",
  details: "Request Details",
  admin: "Admin Dashboard",
};
function text(v: unknown) {
  return v == null
    ? "Not recorded"
    : typeof v === "object"
      ? JSON.stringify(v)
      : String(v).replaceAll("_", " ");
}
function Feedback({ error }: { error: unknown }) {
  return error ? (
    <p role="alert" className="notice">
      {errorMessage(error)}
    </p>
  ) : null;
}
function Data({
  path,
  params,
  children,
}: {
  path: string;
  params?: object;
  children: (data: Page) => ReactNode;
}) {
  const q = useQuery({
    queryKey: [path, params],
    queryFn: () => get<Page>(path, params),
  });
  return (
    <>
      <Feedback error={q.error} />
      {q.isPending ? (
        <p role="status">Loading records…</p>
      ) : q.data ? (
        children(q.data)
      ) : (
        <Button onClick={() => q.refetch()}>Retry</Button>
      )}
    </>
  );
}
async function mutate(path: string, body: unknown, method = "post") {
  return (await api.request({ url: path, method, data: body })).data.data;
}
type Field = {
  name: string;
  label?: string;
  type?: string;
  options?: string[] | { value: string; label: string }[];
  optional?: boolean;
};
function Editor({
  fields,
  initial = {},
  save,
  label = "Save changes",
}: {
  fields: Field[];
  initial?: Record<string, unknown>;
  save: (v: Record<string, unknown>) => Promise<void>;
  label?: string;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>();
  const [success, setSuccess] = useState(false);
  const [preview, setPreview] = useState<Record<string, unknown>>(initial);
  return (
    <form
      className="workspace-form live-form"
      onChange={(e) => {
        const el = e.target;
        if (!(
          el instanceof HTMLInputElement ||
          el instanceof HTMLSelectElement ||
          el instanceof HTMLTextAreaElement
        ))
          return;
        setPreview((p) => ({
          ...p,
          [el.name]:
            el instanceof HTMLInputElement && el.type === "checkbox"
              ? el.checked
              : el.value,
        }));
      }}
      onSubmit={async (e) => {
        e.preventDefault();
        const v: Record<string, unknown> = {};
        const form = new FormData(e.currentTarget);
        for (const f of fields)
          v[f.name] =
            f.type === "checkbox"
              ? form.has(f.name)
              : f.type === "number"
                ? Number(form.get(f.name))
                : f.type === "date"
                  ? form.get(f.name) || null
                  : form.get(f.name);
        setBusy(true);
        setError(undefined);
        setSuccess(false);
        try {
          await save(v);
          setSuccess(true);
        } catch (e) {
          setError(e);
        } finally {
          setBusy(false);
        }
      }}
    >
      {fields.map((f) => (
        <div className={`field field-${f.name}`} key={f.name}>
          <label htmlFor={`${f.name}-field`}>
            {f.label ||
              f.name.replaceAll("_", " ").replace(/^./, (c) => c.toUpperCase())}
            {!f.optional && f.type !== "checkbox" && (
              <span className="required-star"> *</span>
            )}
          </label>
          {f.name === "urgency" ? (
            <div
              className="urgency-options"
              role="group"
              aria-label="Emergency level"
            >
              {["CRITICAL", "HIGH", "NORMAL"].map((level) => (
                <label key={level} className={level.toLowerCase()}>
                  <input
                    type="radio"
                    name="urgency"
                    value={level}
                    defaultChecked={
                      initial.urgency === level ||
                      (!initial.urgency && level === "NORMAL")
                    }
                  />
                  <span>{level[0] + level.slice(1).toLowerCase()}</span>
                </label>
              ))}
            </div>
          ) : f.name === "notes" ? (
            <textarea
              id={`${f.name}-field`}
              name={f.name}
              defaultValue={String(initial[f.name] || "")}
              placeholder="Additional information for the hospital…"
              maxLength={2000}
              rows={3}
            />
          ) : f.options ? (
            <select
              id={`${f.name}-field`}
              name={f.name}
              defaultValue={String(initial[f.name] || "")}
              required={!f.optional}
            >
              {f.options.map((o) => (
                <option
                  key={typeof o === "string" ? o : o.value}
                  value={typeof o === "string" ? o : o.value}
                >
                  {typeof o === "string" ? o : o.label}
                </option>
              ))}
            </select>
          ) : f.type === "checkbox" ? (
            <input
              id={`${f.name}-field`}
              name={f.name}
              type="checkbox"
              defaultChecked={!!initial[f.name]}
            />
          ) : (
            <input
              id={`${f.name}-field`}
              name={f.name}
              type={f.type || "text"}
              defaultValue={
                initial[f.name] == null ? "" : String(initial[f.name])
              }
              required={!f.optional}
              min={f.type === "number" ? 1 : undefined}
              max={
                f.type === "number"
                  ? 100
                  : f.type === "date"
                    ? new Date().toISOString().slice(0, 10)
                    : undefined
              }
              maxLength={160}
              placeholder={
                f.type === "date"
                  ? undefined
                  : `Enter ${f.label?.toLowerCase() || f.name.replaceAll("_", " ")}`
              }
            />
          )}
        </div>
      ))}
      {fields.some((f) => f.name === "units_required") && (
        <div className="request-preview">
          <Activity size={19} />
          <span>
            Request preview:{" "}
            <strong>
              {String(preview.units_required || 1)} units of{" "}
              {String(preview.blood_group || "selected")} blood
            </strong>{" "}
            · {String(preview.urgency || "NORMAL").toLowerCase()} priority
          </span>
        </div>
      )}
      <div className="form-submit">
        <Button disabled={busy}>
          {busy ? "Saving…" : label}
          <ArrowUpRight size={16} />
        </Button>
        <span>Your information is protected.</span>
      </div>
      <Feedback error={error} />
      {success && (
        <p className="save-success" role="status">
          <CheckCircle2 size={17} />
          Saved successfully.
        </p>
      )}
    </form>
  );
}

function Records({ data, request = false }: { data: Page; request?: boolean }) {
  return (
    <div className={request ? "request-card-grid" : "record-list"}>
      {data.items.length === 0 && (
        <div className="panel empty-records">
          <SearchIcon />
          <h3>No matching records yet</h3>
          <p>Try another filter or check back for new connections.</p>
        </div>
      )}
      {data.items.map((r, i) => (
        <motion.article
          initial={{ opacity: 0, y: 14 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: Math.min(i * 0.045, 0.35) }}
          whileHover={{ y: -3 }}
          className={`panel live-row ${request ? "request-card" : ""}`}
          key={r.id}
        >
          <div className="record-main">
            {!!r.blood_group && (
              <span className="blood-token">{text(r.blood_group)}</span>
            )}
            <div>
              <h3>
                {text(
                  r.hospital_name ||
                    r.display_name ||
                    r.full_name ||
                    r.blood_group ||
                    r.title ||
                    r.action ||
                    "Donation",
                )}
              </h3>
              <p>
                {[r.city, r.area].filter(Boolean).map(text).join(" · ") ||
                  "vitaDrop community record"}
              </p>
              {!!r.message && <p>{text(r.message)}</p>}
              <div className="record-badges">
                {[
                  r.status,
                  r.response,
                  r.role,
                  r.verification_status,
                  r.urgency,
                ]
                  .filter(Boolean)
                  .map((value, i) => (
                    <Status key={i} value={value} />
                  ))}
              </div>
              {!!r.units && (
                <p>
                  {text(r.units)} confirmed unit · {text(r.confirmed_at)}
                </p>
              )}
              {!!r.units_required && (
                <p className="units-needed">
                  <b>{text(r.units_required)}</b> units required
                </p>
              )}
            </div>
          </div>
          {request ? (
            <Button asChild variant="secondary">
              <Link href={`/requests/${r.id}`}>
                View request <ArrowUpRight size={16} />
              </Link>
            </Button>
          ) : (
            !!r.contact_number && (
              <a className="contact-link" href={`tel:${r.contact_number}`}>
                {text(r.contact_number)}
              </a>
            )
          )}
        </motion.article>
      ))}
    </div>
  );
}
const profileFields: Field[] = [
  { name: "blood_group", options: groups },
  { name: "contact_number" },
  { name: "city" },
  { name: "area" },
  { name: "last_donation_date", type: "date", optional: true },
  { name: "is_available", type: "checkbox" },
];
function Donor({ page }: { page: string }) {
  const qc = useQueryClient();
  const u = useSession((s) => s.user);
  const q = useQuery({
    queryKey: ["donor"],
    queryFn: () => get<Row>("/donors/me"),
  });
  const matching = useQuery({
    queryKey: ["donor-compatible-count"],
    queryFn: () => get<Page>("/donors/me/compatible-requests"),
  });
  const h = useQuery({
    queryKey: ["donations"],
    queryFn: () => get<Page>("/donors/me/donations"),
  });
  if (!q.data)
    return (
      <>
        <Feedback error={q.error} />
        <p>Loading profile…</p>
      </>
    );
  const d = q.data;
  return (
    <>
      {page === "profile" ? (
        <section className="panel">
          <h2>{u?.full_name}</h2>
          <p>{u?.email}</p>
          <Editor
            fields={profileFields}
            initial={d}
            save={async (v) => {
              await mutate("/donors/me", v, "patch");
              await qc.invalidateQueries();
            }}
          />
          <Editor
            fields={[{ name: "full_name", label: "Full name" }]}
            initial={{ full_name: u?.full_name }}
            save={async (v) => {
              const user = await mutate("/users/me", v, "patch");
              useSession.getState().set(user, useSession.getState().token);
            }}
          />
        </section>
      ) : (
        <>
          <section className="welcome-banner">
            <span className="welcome-icon">
              <HeartHandshake />
            </span>
            <div>
              <span className="portal-eyebrow">
                A LITTLE OF YOU. A LIFETIME FOR SOMEONE.
              </span>
              <h2>Welcome back, {u?.full_name.split(" ")[0]}</h2>
              <p>Your contribution can save someone’s life.</p>
            </div>
            <span className="live-indicator">
              <i />
              Donor portal
            </span>
          </section>
          <div className="donor-metrics">
            <Metric
              label="Blood group"
              value={String(d.blood_group)}
              icon={<Droplet />}
            />
            <Metric
              label="Confirmed donations"
              value={h.data?.total ?? "—"}
              icon={<HeartHandshake />}
              color="green"
            />
            <Metric
              label="Matching requests"
              value={matching.data?.total ?? "—"}
              icon={<Activity />}
              color="blue"
            />
          </div>
          <section className="panel availability-panel">
            <div>
              <h2>Donation availability</h2>
              <p className={d.is_available ? "green" : ""}>
                {d.is_available
                  ? "Available for requests"
                  : "Currently unavailable"}
              </p>
            </div>
            <Button
              variant={d.is_available ? "secondary" : "primary"}
              onClick={async () => {
                try {
                  await mutate(
                    "/donors/me/availability",
                    { is_available: !d.is_available },
                    "patch",
                  );
                  await qc.invalidateQueries();
                } catch (e) {
                  alert(errorMessage(e));
                }
              }}
            >
              {d.is_available ? "Go unavailable" : "Become available"}
            </Button>
          </section>
          <h2>Compatible requests</h2>
          <Data path="/donors/me/compatible-requests">
            {(d) => <Records data={d} request />}
          </Data>
          <details className="panel">
            <summary>My responses</summary>
            <Data path="/donors/me/responses">
              {(d) => (
                <>
                  {d.items.map((r) => (
                    <Link
                      className="live-row"
                      key={r.id}
                      href={`/requests/${r.request_id}`}
                    >
                      {text(r.response)} · Request{" "}
                      {text(r.request_id).slice(0, 8)} →
                    </Link>
                  ))}
                </>
              )}
            </Data>
          </details>
          <details className="panel">
            <summary>Donation history</summary>
            {h.data && <Records data={h.data} />}
          </details>
        </>
      )}
    </>
  );
}
function Search() {
  const [filters, setFilters] = useState<Record<string, unknown>>();
  const [page, setPage] = useState(1);
  return (
    <>
      <Compatibility />
      <section className="panel search-panel">
        <div className="section-top">
          <div>
            <span className="portal-eyebrow">FIND YOUR CONNECTION</span>
            <h2>Search compatible donors</h2>
          </div>
          <SearchIcon />
        </div>
        <Editor
          initial={{ blood_group: "A+", is_available: true }}
          fields={[
            {
              name: "blood_group",
              label: "Recipient blood group",
              options: groups,
            },
            { name: "city", optional: true },
            { name: "area", optional: true },
            { name: "exact_match_only", type: "checkbox" },
            {
              name: "is_available",
              label: "Available donors only",
              type: "checkbox",
            },
          ]}
          label="Search donors"
          save={async (v) => {
            setFilters(v);
            setPage(1);
          }}
        />
        <Button variant="quiet" onClick={() => setFilters(undefined)}>
          Clear results
        </Button>
        <p className="medical-note">
          Matching is preliminary. Hospital screening and clinical crossmatching
          are required.
        </p>
      </section>
      {filters && (
        <Data path="/matching/donors" params={{ ...filters, page }}>
          {(d) => (
            <>
              <p>{d.total} matching donors</p>
              <Records data={d} />
              <Pager page={page} setPage={setPage} pages={d.total_pages} />
            </>
          )}
        </Data>
      )}
    </>
  );
}
function Pager({
  page,
  pages,
  setPage,
}: {
  page: number;
  pages: number;
  setPage: (p: number) => void;
}) {
  return (
    <div className="live-actions">
      <Button
        variant="secondary"
        disabled={page <= 1}
        onClick={() => setPage(page - 1)}
      >
        Previous
      </Button>
      <span>
        Page {page} of {Math.max(1, pages)}
      </span>
      <Button
        variant="secondary"
        disabled={page >= pages}
        onClick={() => setPage(page + 1)}
      >
        Next
      </Button>
    </div>
  );
}
function RequestList() {
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);
  const u = useSession((s) => s.user);
  return (
    <>
      {u?.role !== "DONOR" && (
        <Button asChild>
          <Link href="/requests/new">Create request</Link>
        </Button>
      )}
      <div className="workspace-filters">
        {["", "OPEN", "DONOR_FOUND", "FULFILLED", "CANCELLED"].map((s) => (
          <Button
            key={s}
            variant={status === s ? "primary" : "secondary"}
            onClick={() => {
              setStatus(s);
              setPage(1);
            }}
          >
            {s ? text(s) : "All requests"}
          </Button>
        ))}
      </div>
      <Data path="/requests" params={{ status: status || undefined, page }}>
        {(d) => (
          <>
            <Records data={d} request />
            <Pager page={page} pages={d.total_pages} setPage={setPage} />
          </>
        )}
      </Data>
    </>
  );
}
function NewRequest() {
  const u = useSession((s) => s.user);
  const router = useRouter();
  const h = useQuery({
    queryKey: ["hospital"],
    queryFn: () => get<Row>("/hospitals/me"),
    enabled: u?.role === "HOSPITAL",
  });
  const hs = useQuery({
    queryKey: ["hospitals-verified"],
    queryFn: () =>
      get<Page>("/admin/hospitals", {
        verification_status: "VERIFIED",
        page_size: 100,
      }),
    enabled: u?.role === "ADMIN",
  });
  if (
    u?.role === "HOSPITAL" &&
    (!h.data || h.data.verification_status !== "VERIFIED")
  )
    return (
      <p className="notice">
        Hospital verification is required before creating requests.
      </p>
    );
  return (
    <section className="panel emergency-form-panel">
      <div className="section-top">
        <span className="icon-tile">
          <Activity />
        </span>
        <div>
          <span className="portal-eyebrow">WHEN EVERY MOMENT MATTERS</span>
          <h2>Create emergency request</h2>
          <p>Find suitable blood donors quickly.</p>
        </div>
      </div>
      <div className="hospital-snapshot">
        <Building2 size={19} />
        {text(h.data?.hospital_name || "Choose a verified hospital below")}
      </div>
      <Editor
        initial={{
          ...h.data,
          blood_group: "A+",
          urgency: "NORMAL",
          units_required: 1,
        }}
        fields={[
          ...(u?.role === "ADMIN"
            ? [
                {
                  name: "hospital_id",
                  label: "Hospital",
                  options: [
                    { value: "", label: "Select hospital" },
                    ...(hs.data?.items.map((r) => ({
                      value: r.id,
                      label: text(r.hospital_name),
                    })) || []),
                  ],
                },
              ]
            : []),
          { name: "blood_group", options: groups },
          { name: "units_required", type: "number" },
          { name: "city" },
          { name: "area" },
          { name: "urgency", options: ["NORMAL", "HIGH", "CRITICAL"] },
          { name: "contact_number" },
          { name: "notes", optional: true },
        ]}
        label="Submit request"
        save={async (v) => {
          const r = await mutate("/requests", v);
          router.push(`/requests/${r.id}`);
        }}
      />
    </section>
  );
}
function Details({ id }: { id: string }) {
  const u = useSession((s) => s.user);
  const qc = useQueryClient();
  const q = useQuery({
    queryKey: ["request", id],
    queryFn: () => get<Row>(`/requests/${id}`),
  });
  const p = useQuery({
    queryKey: ["progress", id],
    queryFn: () =>
      get<Record<string, number | string>>(`/requests/${id}/progress`),
  });
  const r = q.data;
  if (!r)
    return (
      <>
        <Feedback error={q.error} />
        <p>Loading request…</p>
      </>
    );
  const active = ["OPEN", "DONOR_FOUND"].includes(String(r.status));
  const manager = u?.role !== "DONOR";
  return (
    <>
      <section className="panel">
        <h2>
          {text(r.hospital_name)} · {text(r.blood_group)}
        </h2>
        <p>
          {text(r.city)} / {text(r.area)} · {text(r.urgency)} · {text(r.status)}
        </p>
        <p>{text(r.notes)}</p>
        <p>Created: {text(r.created_at)}</p>
        <a href={`tel:${r.contact_number}`}>{text(r.contact_number)}</a>
        {!!r.fulfilled_at && <p>Fulfilled: {text(r.fulfilled_at)}</p>}
        {!!r.cancelled_at && (
          <p>
            Cancelled: {text(r.cancelled_at)} — {text(r.cancellation_reason)}
          </p>
        )}
      </section>
      <Feedback error={p.error} />
      {p.data && (
        <ProgressTracker
          required={Number(p.data.units_required)}
          received={Number(p.data.units_received)}
          accepted={Number(p.data.accepted_donors)}
          status={String(p.data.status)}
        />
      )}
      {active &&
        (manager ? (
          <>
            <details className="panel">
              <summary>Edit request</summary>
              <Editor
                initial={r}
                fields={[
                  { name: "units_required", type: "number" },
                  { name: "urgency", options: ["NORMAL", "HIGH", "CRITICAL"] },
                  { name: "notes", optional: true },
                ]}
                save={async (v) => {
                  await mutate(`/requests/${id}`, v, "patch");
                  await qc.invalidateQueries();
                }}
              />
            </details>
            <details className="panel">
              <summary>Cancel request</summary>
              <Editor
                fields={[{ name: "reason", label: "Cancellation reason" }]}
                label="Confirm cancellation"
                save={async (v) => {
                  await mutate(`/requests/${id}/cancel`, v);
                  await qc.invalidateQueries();
                }}
              />
            </details>
          </>
        ) : (
          <section className="panel">
            <Editor
              fields={[{ name: "response", options: ["ACCEPTED", "DECLINED"] }]}
              label="Confirm response"
              save={async (v) => {
                await mutate(`/requests/${id}/respond`, v);
                await qc.invalidateQueries();
              }}
            />
          </section>
        ))}
      {manager && (
        <>
          <h2>Donor responses</h2>
          <Data path={`/requests/${id}/responses`}>
            {(d) => (
              <>
                {d.items.length === 0 && <p>No responses yet.</p>}
                {d.items.map((s) => (
                  <section className="panel" key={s.id}>
                    <p>
                      Donor {text(s.donor_id).slice(0, 8)} · {text(s.response)}
                    </p>
                    {active && s.response === "ACCEPTED" && (
                      <Editor
                        fields={[
                          {
                            name: "confirm",
                            label:
                              "I confirm an actual one-unit donation occurred",
                            type: "checkbox",
                          },
                        ]}
                        label="Confirm donation"
                        save={async (v) => {
                          if (!v.confirm)
                            throw new Error(
                              "Confirm that a donation occurred first.",
                            );
                          await mutate(`/requests/${id}/confirm-donation`, {
                            response_id: s.id,
                          });
                          await qc.invalidateQueries();
                        }}
                      />
                    )}
                  </section>
                ))}
              </>
            )}
          </Data>
          <h2>Matching donors</h2>
          <Data path={`/requests/${id}/matches`}>
            {(d) => <Records data={d} />}
          </Data>
        </>
      )}
    </>
  );
}
function Admin() {
  const [tab, setTab] = useState("overview");
  const [page, setPage] = useState(1);
  const [filter, setFilter] = useState("");
  const [actionError, setActionError] = useState<unknown>();
  const [working, setWorking] = useState("");
  const qc = useQueryClient();
  async function update(path: string, value: object, question: string) {
    if (!window.confirm(question)) return;
    setActionError(undefined);
    setWorking(path);
    try {
      await mutate(path, value, "patch");
      await qc.invalidateQueries();
    } catch (e) {
      setActionError(e);
    } finally {
      setWorking("");
    }
  }
  return (
    <>
      <div
        className="live-actions portal-tabs"
        role="tablist"
        aria-label="Administration sections"
      >
        {["overview", "donors", "hospitals", "requests", "users"].map(
          (t, i) => {
            const Icon = [
              LayoutDashboard,
              Users,
              Building2,
              ClipboardList,
              UserRound,
            ][i];
            return (
              <Button
                role="tab"
                aria-selected={tab === t}
                variant={tab === t ? "primary" : "quiet"}
                key={t}
                onClick={() => {
                  setTab(t);
                  setPage(1);
                  setFilter("");
                }}
              >
                <Icon size={17} />
                {t[0].toUpperCase() + t.slice(1)}
              </Button>
            );
          },
        )}
      </div>
      {tab === "overview" ? (
        <AdminOverview />
      ) : tab === "requests" ? (
        <RequestList />
      ) : (
        <>
          <div className="management-heading">
            <div>
              <h2>
                {tab === "hospitals"
                  ? "Hospital verification"
                  : tab === "donors"
                    ? "Donor community"
                    : "User management"}
              </h2>
              <p>
                {tab === "hospitals"
                  ? "Review accounts and enable verified hospitals to request blood."
                  : "Keep your community information up to date."}
              </p>
            </div>
            <label className="field">
              Filter records
              <select
                value={filter}
                onChange={(e) => {
                  setFilter(e.target.value);
                  setPage(1);
                }}
              >
                <option value="">All {tab}</option>
                {(tab === "hospitals"
                  ? ["PENDING", "VERIFIED", "REJECTED"]
                  : tab === "donors"
                    ? groups
                    : ["DONOR", "HOSPITAL", "ADMIN"]
                ).map((v) => (
                  <option key={v}>{v}</option>
                ))}
              </select>
            </label>
          </div>
          <Feedback error={actionError} />
          <Data
            path={`/admin/${tab}`}
            params={{
              page,
              verification_status:
                tab === "hospitals" ? filter || undefined : undefined,
              blood_group: tab === "donors" ? filter || undefined : undefined,
              role: tab === "users" ? filter || undefined : undefined,
            }}
          >
            {(d) => (
              <>
                <div className="management-count">
                  {d.total} records · Live database
                </div>
                <div className="management-grid">
                  {d.items.map((r) => (
                    <article className="panel management-card" key={r.id}>
                      <div className="section-top">
                        <span className="icon-tile">
                          {tab === "hospitals" ? (
                            <Building2 />
                          ) : tab === "donors" ? (
                            <Droplet />
                          ) : (
                            <UserRound />
                          )}
                        </span>
                        <Status
                          value={
                            r.verification_status ||
                            r.role ||
                            (r.is_available ? "AVAILABLE" : "UNAVAILABLE")
                          }
                        />
                      </div>
                      <h3>
                        {text(
                          r.hospital_name ||
                            r.full_name ||
                            `${r.blood_group} donor`,
                        )}
                      </h3>
                      <p>
                        {tab === "users"
                          ? text(r.email)
                          : [r.city, r.area].map(text).join(" · ")}
                      </p>
                      {!!r.contact_number && (
                        <a
                          className="contact-link"
                          href={`tel:${r.contact_number}`}
                        >
                          {text(r.contact_number)}
                        </a>
                      )}
                      {tab === "hospitals" ? (
                        <>
                          <div className="management-actions">
                            <Button
                              disabled={
                                !!working ||
                                r.verification_status === "VERIFIED"
                              }
                              onClick={() =>
                                update(
                                  `/admin/hospitals/${r.id}/verification`,
                                  { verification_status: "VERIFIED" },
                                  `Verify ${r.hospital_name}? This enables blood requests and donor search.`,
                                )
                              }
                            >
                              <ShieldCheck size={16} />
                              {r.verification_status === "VERIFIED"
                                ? "Verified"
                                : "Verify hospital"}
                            </Button>
                            <Button
                              variant="secondary"
                              disabled={
                                !!working ||
                                r.verification_status === "REJECTED"
                              }
                              onClick={() =>
                                update(
                                  `/admin/hospitals/${r.id}/verification`,
                                  { verification_status: "REJECTED" },
                                  `Reject ${r.hospital_name}?`,
                                )
                              }
                            >
                              Reject
                            </Button>
                          </div>
                          <details className="record-details">
                            <summary>Hospital details</summary>
                            <p>{text(r.address)}</p>
                            <p>Registration: {text(r.registration_number)}</p>
                          </details>
                        </>
                      ) : tab === "users" ? (
                        <div className="management-actions">
                          <Status value={r.is_active ? "ACTIVE" : "INACTIVE"} />
                          <Button
                            variant="secondary"
                            disabled={!!working}
                            onClick={() =>
                              update(
                                `/admin/users/${r.id}/status`,
                                { is_active: !r.is_active },
                                `${r.is_active ? "Deactivate" : "Activate"} ${r.full_name}?`,
                              )
                            }
                          >
                            {r.is_active ? "Deactivate" : "Activate"}
                          </Button>
                        </div>
                      ) : (
                        <details className="record-details">
                          <summary>Edit donor information</summary>
                          <Editor
                            initial={r}
                            fields={profileFields}
                            save={async (v) => {
                              await mutate(`/admin/donors/${r.id}`, v, "patch");
                              await qc.invalidateQueries();
                            }}
                          />
                        </details>
                      )}
                    </article>
                  ))}
                </div>
                <Pager page={page} pages={d.total_pages} setPage={setPage} />
              </>
            )}
          </Data>
        </>
      )}
    </>
  );
}
function Chat() {
  const [open, setOpen] = useState(false);
  const [id, setId] = useState("");
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>();
  const [messages, setMessages] = useState<{ role: string; content: string }[]>(
    [],
  );
  const sessions = useQuery({
    queryKey: ["chat-sessions"],
    queryFn: () => get<Page>("/chat/sessions"),
    enabled: open,
  });
  return (
    <div className="live-chat">
      <Button aria-label="Toggle chatbot" onClick={() => setOpen(!open)}>
        {open ? <X /> : <MessageCircle />}
      </Button>
      {open && (
        <section className="live-chat-panel">
          <header>
            <h2>vitaDrop AI</h2>
            <Button
              variant="quiet"
              onClick={() => {
                setId("");
                setMessages([]);
              }}
            >
              New chat
            </Button>
            <Button
              variant="quiet"
              aria-label="Close chat"
              onClick={() => setOpen(false)}
            >
              <X />
            </Button>
          </header>
          <label>
            Conversation
            <select
              value={id}
              onChange={async (e) => {
                setId(e.target.value);
                if (!e.target.value) {
                  setMessages([]);
                  return;
                }
                try {
                  const r = await get<{
                    messages: { items: { role: string; content: string }[] };
                  }>(`/chat/sessions/${e.target.value}`);
                  setMessages(r.messages.items);
                } catch (e) {
                  setError(e);
                }
              }}
            >
              <option value="">New conversation</option>
              {sessions.data?.items.map((s) => (
                <option value={s.id} key={s.id}>
                  {text(s.title)}
                </option>
              ))}
            </select>
          </label>
          <div className="live-chat-messages" aria-live="polite">
            {!messages.length && (
              <p>
                Ask about compatibility, your availability, requests, or
                platform statistics. All answers use your authorized account.
              </p>
            )}
            {messages.map((m, i) => (
              <article key={i} className={m.role}>
                <Markdown>{m.content}</Markdown>
              </article>
            ))}
            {busy && <p>Responding…</p>}
            <Feedback error={error} />
          </div>
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              if (busy || !input.trim()) return;
              const value = input;
              setBusy(true);
              setError(undefined);
              try {
                let active = id;
                if (!active) {
                  const s = await mutate("/chat/sessions", {});
                  active = s.id;
                  setId(active);
                }
                setMessages((m) => [...m, { role: "user", content: value }]);
                setInput("");
                const r = await mutate(`/chat/sessions/${active}/messages`, {
                  message: value,
                });
                setMessages((m) => [
                  ...m,
                  {
                    role: "assistant",
                    content: r.reply,
                  },
                ]);
                await sessions.refetch();
              } catch (e) {
                setError(e);
                setInput(value);
              } finally {
                setBusy(false);
              }
            }}
          >
            <input
              aria-label="Chat message"
              value={input}
              maxLength={4000}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask vitaDrop AI…"
            />
            <Button aria-label="Send message" disabled={busy || !input.trim()}>
              <Send size={18} />
            </Button>
          </form>
        </section>
      )}
    </div>
  );
}
function Shell({ page, id }: { page: string; id?: string }) {
  const { user, ready } = useSession();
  const router = useRouter();
  const qc = useQueryClient();
  const [notifications, setNotifications] = useState(false);
  const notes = useQuery({
    queryKey: ["notifications"],
    queryFn: () => get<Page>("/notifications"),
    enabled: !!user,
    refetchInterval: 30000,
  });
  const hospital = useQuery({
    queryKey: ["hospital"],
    queryFn: () => get<Row>("/hospitals/me"),
    enabled: user?.role === "HOSPITAL",
  });
  useEffect(() => {
    if (!ready) void restore();
  }, [ready]);
  const denied =
    !!user &&
    ((["dashboard", "profile"].includes(page) && user.role !== "DONOR") ||
      (page === "admin" && user.role !== "ADMIN") ||
      (["search", "new"].includes(page) && user.role === "DONOR"));
  useEffect(() => {
    if (ready && !user) router.replace("/auth");
    else if (user && denied) router.replace(home(user));
  }, [user, ready, router, denied]);
  if (!ready || !user || denied)
    return (
      <div className="portal-loading">
        <span className="loading-drop">
          <Droplet size={35} />
        </span>
        <strong>vitaDrop</strong>
        <span>
          Connecting your community<span className="loading-dots">…</span>
        </span>
      </div>
    );
  const navIcons = [LayoutDashboard, ClipboardList, SearchIcon, Plus];
  const links =
    user.role === "DONOR"
      ? [
          ["/donor/dashboard", "Dashboard"],
          ["/donor/profile", "Profile"],
          ["/requests", "Blood requests"],
        ]
      : user.role === "HOSPITAL"
        ? [
            ["/requests", "Blood requests"],
            ["/requests/new", "Create request"],
            ["/donors/search", "Find donors"],
          ]
        : [
            ["/admin/dashboard", "Admin dashboard"],
            ["/requests", "Blood requests"],
            ["/requests/new", "Create request"],
            ["/donors/search", "Find donors"],
          ];
  return (
    <div className="workspace portal-dark">
      <aside className="workspace-nav">
        <Link href="/" className="portal-brand">
          <span>
            <Droplet size={25} />
          </span>
          <div>
            <strong>vitaDrop</strong>
            <small>
              {user.role === "ADMIN"
                ? "Administration panel"
                : user.role === "DONOR"
                  ? "Donor portal"
                  : "Hospital portal"}
            </small>
          </div>
        </Link>
        <span className="nav-caption">WORKSPACE</span>
        <nav>
          {links.map(([href, label], i) => {
            const Icon = href.includes("profile")
              ? UserRound
              : href.includes("search")
                ? SearchIcon
                : href.includes("/new")
                  ? Plus
                  : href === "/requests"
                    ? ClipboardList
                    : navIcons[i % navIcons.length];
            return (
              <Link
                className={
                  (page === "admin" && href === "/admin/dashboard") ||
                  (page === "dashboard" && href === "/donor/dashboard") ||
                  (page === "profile" && href === "/donor/profile") ||
                  (page === "search" && href === "/donors/search") ||
                  (page === "new" && href === "/requests/new") ||
                  (page === "requests" && href === "/requests")
                    ? "nav-active"
                    : ""
                }
                key={href}
                href={href}
              >
                <Icon size={18} />
                {label}
              </Link>
            );
          })}
        </nav>
        <div className="sidebar-note">
          <HeartHandshake />
          <strong>A connection that matters.</strong>
          <p>Together, we make care possible.</p>
        </div>
        <Button
          variant="quiet"
          onClick={async () => {
            try {
              await api.post("/auth/logout");
              qc.clear();
              useSession.getState().set(null, null);
              router.replace("/auth");
            } catch (e) {
              alert(errorMessage(e));
            }
          }}
        >
          <LogOut size={17} />
          Log out
        </Button>
      </aside>
      <main className="workspace-main">
        <div className="live-actions portal-topbar">
          <div className="portal-breadcrumb">
            vitaDrop <span>/</span> {titles[page]}
          </div>
          <ThemeToggle />
          <div className="account-chip">
            <span className="account-avatar">
              {user.full_name
                .split(" ")
                .map((n) => n[0])
                .slice(0, 2)
                .join("")}
            </span>
            <span>
              {user.full_name}
              <small>{user.role.toLowerCase()} account</small>
            </span>
          </div>
          <Button
            variant="quiet"
            onClick={() => setNotifications(!notifications)}
          >
            <Bell size={18} />
            Notifications{" "}
            {notes.data?.items.filter((n) => !n.is_read).length || ""}
          </Button>
        </div>
        {notifications && (
          <section className="panel">
            <h2>Notifications</h2>
            <Button
              onClick={async () => {
                await mutate("/notifications/read-all", {}, "patch");
                await qc.invalidateQueries();
              }}
            >
              Mark all read
            </Button>
            <Records
              data={notes.data || { items: [], total: 0, total_pages: 0 }}
            />
          </section>
        )}
        <header className="workspace-heading">
          <span className="portal-eyebrow">
            CONNECTING DONORS. SAVING LIVES.
          </span>
          <h1>{titles[page]}</h1>
          <p>
            {page === "admin"
              ? "A clear view of your community. Meaningful control at every step."
              : page === "new"
                ? "Connect a patient’s need with a community ready to help."
                : "Every connection is a chance to make a difference."}
          </p>
        </header>
        {hospital.data && (
          <details className="panel">
            <summary>
              {text(hospital.data.hospital_name)} ·{" "}
              {text(hospital.data.verification_status)} · Edit hospital profile
            </summary>
            <p>Identity or address changes require renewed verification.</p>
            <Editor
              initial={hospital.data}
              fields={[
                { name: "hospital_name" },
                { name: "contact_number" },
                { name: "city" },
                { name: "area" },
                { name: "address" },
              ]}
              save={async (v) => {
                await mutate("/hospitals/me", v, "patch");
                await qc.invalidateQueries();
              }}
            />
          </details>
        )}
        {page === "dashboard" || page === "profile" ? (
          <Donor page={page} />
        ) : page === "search" ? (
          <Search />
        ) : page === "new" ? (
          <NewRequest />
        ) : page === "requests" ? (
          <RequestList />
        ) : page === "details" ? (
          <Details id={id || ""} />
        ) : (
          <Admin />
        )}
        <p className="medical-note">
          Availability is not medical eligibility. Hospital screening and
          crossmatching are required.
        </p>
      </main>
      <Chat key={user.id} />
    </div>
  );
}
export default function LiveWorkspace(props: { page: string; id?: string }) {
  const [client] = useState(
    () => new QueryClient({ defaultOptions: { queries: { retry: 1 } } }),
  );
  return (
    <QueryClientProvider client={client}>
      <Shell {...props} />
    </QueryClientProvider>
  );
}
