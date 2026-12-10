import type { Metadata } from "next";
import { guardedWorkspace } from "@/components/workspace";

export const metadata: Metadata = { title: "Admin Dashboard" };

export default function Page() {
  return guardedWorkspace("admin");
}
