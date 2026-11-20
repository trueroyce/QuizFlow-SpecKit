// Bonus BF-03: one join link for copying and, only when a phone could open it, a QR code of the same link.
// The link carries the activity code only; students still choose a group and type its password.
import { useEffect, useRef, useState } from "react";
import QRCode from "qrcode";

export interface JoinLinkInfo {
  path: string;
  url: string | null;
  lan: boolean;
}

/** QR as an inline SVG data URL, made in the browser; the link is never sent to another service. */
export function QrImage({ url, label = "加入連結 QR 碼", size = 200 }: { url: string; label?: string; size?: number }) {
  const [src, setSrc] = useState<string | null>(null);
  useEffect(() => {
    let alive = true;
    QRCode.toString(url, { type: "svg", margin: 1, errorCorrectionLevel: "M" })
      .then((svg) => {
        if (alive) setSrc(`data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`);
      })
      .catch(() => setSrc(null));
    return () => {
      alive = false;
    };
  }, [url]);
  if (!src) return null;
  return <img className="join-qr" src={src} alt={label} width={size} height={size} />;
}

/** `join` comes with the join-info reply the page already loads; without it only a local link is offered. */
export function JoinLink({ activityCode, join }: { activityCode: string; join?: JoinLinkInfo }) {
  const [copyState, setCopyState] = useState<"copied" | "manual" | null>(null);
  const linkInput = useRef<HTMLInputElement>(null);
  const info: JoinLinkInfo = join ?? { path: `/?code=${activityCode}`, url: null, lan: false };
  const link = info.url ?? `${window.location.origin}${info.path}`;

  async function copy() {
    try {
      await navigator.clipboard.writeText(link);
      setCopyState("copied");
    } catch {
      linkInput.current?.focus();
      linkInput.current?.select();
      setCopyState("manual");
    }
  }

  return (
    <div className="join-link">
      <label className="tv2-field">
        加入連結
        <input ref={linkInput} readOnly value={link} onFocus={(e) => e.target.select()} />
      </label>
      <button type="button" className="secondary tv2-btn tv2-secondary tv2-sm" onClick={() => void copy()}>
        {copyState === "copied" ? "已複製" : "複製連結"}
      </button>
      {copyState === "manual" && <p role="status">無法自動複製。已選取連結，請按 Ctrl+C（或使用選單的「複製」）。</p>}
      {info.url ? (
        <>
          <QrImage url={info.url} />
          <p className="muted">學生手機需與這台電腦在同一個網路。連結只帶入活動碼，仍需組別密碼。</p>
        </>
      ) : (
        <p className="muted">
          目前只在本機啟動，手機無法使用這個連結，所以不提供 QR 碼。要讓手機掃碼，請用
          <span className="code"> run_local.py --lan </span>啟動。
        </p>
      )}
    </div>
  );
}
