import {
  Activity,
  ArrowRight,
  ClipboardPlus,
  Droplet,
  Heart,
  HeartHandshake,
  Hospital,
  Search,
  ShieldCheck,
  UserRoundPlus,
} from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { Brand } from "@/components/brand";
import { PublicNav } from "@/components/public-nav";
import { Button } from "@/components/ui/button";

const steps = [
  {
    icon: UserRoundPlus,
    title: "Register",
    description:
      "Join as a blood donor or register your hospital to coordinate requests.",
  },
  {
    icon: Search,
    title: "Connect",
    description:
      "Hospitals look for compatible donors. Donors can review requests and choose how to respond.",
  },
  {
    icon: HeartHandshake,
    title: "Save Lives",
    description:
      "Coordinate with the hospital and track each donation through confirmation.",
  },
];

const groups = ["A+", "A−", "B+", "B−", "AB+", "AB−", "O+", "O−"];

export default function Home() {
  return (
    <>
      <a className="skip-link" href="#main-content">
        Skip to content
      </a>
      <PublicNav />
      <main id="main-content">
        <section className="hero">
          <div className="site-width hero-grid">
            <div className="hero-copy">
              <span className="eyebrow">
                <Activity size={15} aria-hidden /> Connecting Donors. Saving
                Lives.
              </span>
              <h1>
                Every Drop Counts.
                <br />
                <em>Every Life Matters.</em>
              </h1>
              <p>
                Connect with blood donors, find compatible matches, and
                coordinate urgent hospital requests in one place.
              </p>
              <div className="hero-actions">
                <Button asChild>
                  <Link href="/donors/search">
                    Find Blood Now <ArrowRight size={18} aria-hidden />
                  </Link>
                </Button>
                <Button asChild variant="secondary">
                  <Link href="/auth?mode=register&role=donor">
                    <Heart size={18} aria-hidden /> Become a Donor
                  </Link>
                </Button>
              </div>
            </div>
            <div className="hero-art">
              <Image
                src="/images/landing/blood-donation-hero.webp"
                priority
                width={1200}
                height={1200}
                sizes="(max-width: 760px) 92vw, (max-width: 1150px) 46vw, 560px"
                alt="Two hands supporting a crimson blood drop with a heartbeat line"
              />
            </div>
          </div>
        </section>
        <div className="site-width service-bar" aria-label="vitaDrop services">
          <div>
            <span className="tile-icon">
              <HeartHandshake size={24} />
            </span>
            <span>
              <strong>Donor network</strong>
              <small>Register your blood group and availability</small>
            </span>
          </div>
          <div>
            <span className="tile-icon">
              <Droplet size={24} />
            </span>
            <span>
              <strong>Compatible matching</strong>
              <small>Filter by blood group and location</small>
            </span>
          </div>
          <div>
            <span className="tile-icon">
              <ClipboardPlus size={24} />
            </span>
            <span>
              <strong>Request tracking</strong>
              <small>Follow requests through confirmation</small>
            </span>
          </div>
        </div>
        <section
          className="site-width information-grid"
          aria-label="Blood groups and requests"
        >
          <article className="panel">
            <span className="tile-icon">
              <Droplet size={22} />
            </span>
            <h2>Blood groups</h2>
            <p>Sign in to check compatible donors and current availability.</p>
            <ul className="blood-groups" aria-label="Supported blood groups">
              {groups.map((group) => (
                <li key={group}>{group}</li>
              ))}
            </ul>
          </article>
          <article className="panel request-panel">
            <span className="tile-icon">
              <Hospital size={22} />
            </span>
            <h2>Emergency requests</h2>
            <p>
              Sign in to see the requests available to your account and track
              their progress.
            </p>
            <Button asChild variant="secondary">
              <Link href="/requests">
                View Blood Requests <ArrowRight size={17} aria-hidden />
              </Link>
            </Button>
          </article>
        </section>
        <section className="how-section" id="how-it-works">
          <div className="site-width">
            <div className="section-heading">
              <h2>How It Works</h2>
              <p>Three steps to connect donors and hospitals.</p>
            </div>
            <div className="step-grid">
              {steps.map(({ icon: Icon, title, description }) => (
                <article key={title} className="panel">
                  <span className="tile-icon">
                    <Icon size={24} />
                  </span>
                  <h3>{title}</h3>
                  <p>{description}</p>
                </article>
              ))}
            </div>
          </div>
        </section>
      </main>
      <footer className="site-width footer">
        <Brand />
        <span>
          <ShieldCheck size={17} aria-hidden /> Blood Donor &amp; Emergency
          Management
        </span>
      </footer>
    </>
  );
}
