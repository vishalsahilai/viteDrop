import type { Metadata } from "next";
import { guardedWorkspace } from "@/components/workspace";

export const metadata: Metadata = { title: "Blood Requests" };

export default function Page() {
  return guardedWorkspace("requests");
}
