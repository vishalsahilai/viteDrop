import type { Metadata } from "next";
import { guardedWorkspace } from "@/components/workspace";

export const metadata: Metadata = { title: "Donor Profile" };

export default function Page() {
  return guardedWorkspace("profile");
}
