"use client";

import { Menu, X } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { ThemeToggle } from "./theme-toggle";
import { Brand } from "./brand";
import { Button } from "./ui/button";

export function PublicNav() {
  const [expanded, setExpanded] = useState(false);
  return (
    <header className="public-header">
      <div className="site-width nav-row">
        <Brand />
        <ThemeToggle />
        <button
          type="button"
          className="menu-button"
          aria-label={expanded ? "Close menu" : "Open menu"}
          aria-expanded={expanded}
          aria-controls="public-navigation"
          onClick={() => setExpanded(!expanded)}
        >
          {expanded ? <X /> : <Menu />}
        </button>
        <nav
          id="public-navigation"
          className={`public-navigation ${expanded ? "is-open" : ""}`}
          aria-label="Main navigation"
        >
          <div className="nav-links" onClick={() => setExpanded(false)}>
            <Link href="/" aria-current="page">
              Home
            </Link>
            <Link href="/donors/search">Find Donors</Link>
            <Link href="/requests">Blood Requests</Link>
            <Link href="/#how-it-works">How It Works</Link>
          </div>
          <div className="nav-actions">
            <Button asChild variant="secondary">
              <Link href="/auth">Log in</Link>
            </Button>
            <Button asChild>
              <Link href="/auth?mode=register&role=donor">Register</Link>
            </Button>
          </div>
        </nav>
      </div>
    </header>
  );
}
