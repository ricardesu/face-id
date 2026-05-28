import { Camera, Loader2, ScanFace, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";

export function WebcamModal({ open, mode, onClose, onCapture, onProbe }) {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const timerRef = useRef(null);
  const busyRef = useRef(false);
  const [stream, setStream] = useState(null);
  const [status, setStatus] = useState("РљР°РјРµСЂР° Р·Р°РїСѓСЃРєР°РµС‚СЃСЏ...");
  const [confidence, setConfidence] = useState(0);

  useEffect(() => {
    if (!open) return undefined;
    let localStream;

    async function startCamera() {
      try {
        localStream = await navigator.mediaDevices.getUserMedia({
          video: { width: 960, height: 720, facingMode: "user" },
          audio: false
        });
        setStream(localStream);
        if (videoRef.current) {
          videoRef.current.srcObject = localStream;
          await videoRef.current.play();
        }
        setStatus(mode === "login" ? "РЎРєР°РЅРёСЂРѕРІР°РЅРёРµ Р»РёС†Р°..." : "РџРѕРјРµСЃС‚РёС‚Рµ Р»РёС†Рѕ РІ СЂР°РјРєСѓ");
      } catch {
        setStatus("РќРµС‚ РґРѕСЃС‚СѓРїР° Рє РєР°РјРµСЂРµ. Р Р°Р·СЂРµС€РёС‚Рµ РґРѕСЃС‚СѓРї РІ Р±СЂР°СѓР·РµСЂРµ.");
      }
    }

    startCamera();
    return () => {
      clearInterval(timerRef.current);
      if (localStream) localStream.getTracks().forEach((track) => track.stop());
      setStream(null);
      busyRef.current = false;
    };
  }, [mode, open]);

  useEffect(() => {
    if (!open || mode !== "login" || !stream || !onProbe) return undefined;

    timerRef.current = setInterval(async () => {
      if (busyRef.current) return;
      busyRef.current = true;
      try {
        const frame = captureFrame();
        const result = await onProbe(frame);
        setConfidence(Math.round((result.confidence || 0) * 100));
        setStatus(result.message || "РЎРєР°РЅРёСЂРѕРІР°РЅРёРµ Р»РёС†Р°...");
      } finally {
        busyRef.current = false;
      }
    }, 900);

    return () => clearInterval(timerRef.current);
  }, [mode, onProbe, open, stream]);

  if (!open) return null;

  function captureFrame() {
    const video = videoRef.current;
    const canvas = canvasRef.current;
    const width = video.videoWidth || 960;
    const height = video.videoHeight || 720;
    canvas.width = width;
    canvas.height = height;
    canvas.getContext("2d").drawImage(video, 0, 0, width, height);
    return canvas.toDataURL("image/jpeg", 0.82);
  }

  async function handleCapture() {
    const frame = captureFrame();
    await onCapture(frame);
  }

  return (
    <div className="fixed inset-0 z-40 grid place-items-center bg-slate-950/75 p-4 ">
      <div className="w-full max-w-3xl overflow-hidden rounded-[8px] border border-blue-100 bg-white shadow-sm">
        <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
          <div className="flex items-center gap-3">
            <span className="grid h-10 w-10 place-items-center rounded-full bg-blue-500 text-white">
              <ScanFace size={20} />
            </span>
            <div>
              <p className="font-semibold">{mode === "login" ? "Face ID Р°РІС‚РѕСЂРёР·Р°С†РёСЏ" : "Р РµРіРёСЃС‚СЂР°С†РёСЏ Face ID"}</p>
              <p className="text-sm text-slate-500">{status}</p>
            </div>
          </div>
          <button type="button" onClick={onClose} className="icon-button" aria-label="Р—Р°РєСЂС‹С‚СЊ" title="Р—Р°РєСЂС‹С‚СЊ">
            <X size={18} />
          </button>
        </div>
        <div className="relative bg-slate-950">
          <video ref={videoRef} className="aspect-video w-full object-cover" muted playsInline />
          <div className="pointer-events-none absolute inset-8 rounded-[8px] border-2 border-blue-500 " />
          {mode === "login" && (
            <div className="absolute bottom-5 left-5 right-5 h-2 overflow-hidden rounded-full bg-white/20">
              <div className="h-full bg-blue-300 transition-all" style={{ width: `${confidence}%` }} />
            </div>
          )}
          <canvas ref={canvasRef} className="hidden" />
        </div>
        {mode === "register" && (
          <div className="flex justify-end gap-3 px-5 py-4">
            <button type="button" onClick={handleCapture} className="primary-button">
              <Camera size={18} />
              РЎРґРµР»Р°С‚СЊ С„РѕС‚Рѕ
            </button>
          </div>
        )}
        {mode === "login" && (
          <div className="flex items-center gap-3 px-5 py-4 text-sm text-slate-500">
            <Loader2 size={16} className="animate-spin" />
            РђРЅР°Р»РёР· РєР°РґСЂРѕРІ РєР°Р¶РґС‹Рµ 900 РјСЃ
          </div>
        )}
      </div>
    </div>
  );
}


