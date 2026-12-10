import type { Metadata } from "next";
import { guardedWorkspace } from "@/components/workspace";

export const metadata: Metadata = { title: "Find Compatible Donors" };

export default function Page() {
  return guardedWorkspace("search");
}
