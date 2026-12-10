import Link from "next/link";
import { Droplet } from "lucide-react";

export function Brand() {
  return (
    <Link href="/" aria-label="vitaDrop home" className="brand vitadrop-brand">
      <span className="vitadrop-brand-icon" aria-hidden="true">
        <Droplet size={25} />
      </span>
      <span className="vitadrop-brand-copy">
        <strong>vitaDrop</strong>
        <small>BLOOD DONOR NETWORK</small>
      </span>
    </Link>
  );
}
