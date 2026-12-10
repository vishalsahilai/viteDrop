import type { Metadata } from "next";
import { guardedWorkspace } from "@/components/workspace";

export const metadata: Metadata = { title: "Donor Dashboard" };

export default function Page() {
  return guardedWorkspace("dashboard");
}
