import type { Metadata } from "next";
import "./globals.css";
import "./portal.css";
import "./theme.css";
import PageEntrance from "@/components/page-entrance";

export const metadata: Metadata = {
  title: {
    default: "vitaDrop | Blood Donor Network",
    template: "%s | vitaDrop",
  },
  description:
    "vitaDrop connects blood donors and hospitals to coordinate urgent blood requests.",
  icons: { icon: "/images/branding/vitadrop-icon.svg" },
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" data-theme="dark" suppressHydrationWarning>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html: `(function(){try{document.documentElement.dataset.theme=localStorage.getItem('vitadrop-theme')==='light'?'light':'dark'}catch(e){document.documentElement.dataset.theme='dark'}})();`,
          }}
        />
      </head>
      <body>
        <PageEntrance>{children}</PageEntrance>
      </body>
    </html>
  );
}
