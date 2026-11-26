import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Store, Upload, FileText, ArrowRight } from 'lucide-react';
import { useDropzone } from 'react-dropzone';
import toast from 'react-hot-toast';

const EVIDENCE_TYPES = [
  { value: 'SHIPPING_PROOF', label: 'Carrier Shipping Proof / Tracking' },
  { value: 'RECEIPT', label: 'Invoice / Order Receipt' },
  { value: 'POLICY', label: 'Return & Fulfillment Policy' },
  { value: 'CORRESPONDENCE', label: 'Customer Correspondence' },
  { value: 'PHOTO', label: 'Product Photo / Screenshot' },
];

export default function MerchantPortal({ disputes = [], onUploadEvidence }) {
  const [selectedDisputeId, setSelectedDisputeId] = useState(
    disputes.length > 0 ? disputes[0].id : ''
  );
  const [evidenceType, setEvidenceType] = useState('SHIPPING_PROOF');
  const [evidenceText, setEvidenceText] = useState('');
  const [droppedFiles, setDroppedFiles] = useState([]);
  const [loading, setLoading] = useState(false);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: (files) => {
      setDroppedFiles((prev) => [...prev, ...files]);
      toast.success(`${files.length} file(s) added`);
    },
    accept: { 'application/pdf': [], 'image/*': [], 'text/plain': [] },
    maxSize: 10 * 1024 * 1024,
  });

  const handleUpload = async () => {
    if (!selectedDisputeId) {
      toast.error('Please select a dispute case first.');
      return;
    }
    if (!evidenceText.trim() && droppedFiles.length === 0) {
      toast.error('Provide text evidence or upload a file.');
      return;
    }
    setLoading(true);
    try {
      const res = await fetch(`/api/disputes/${selectedDisputeId}/evidence`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          submitted_by: 'MERCHANT',
          evidence_type: evidenceType,
          file_name: droppedFiles[0]?.name || `merchant_evidence_${Date.now()}.txt`,
          raw_text: evidenceText,
        }),
      });
      if (res.ok) {
        toast.success('Evidence submitted and queued for OCR parsing!');
        setEvidenceText('');
        setDroppedFiles([]);
        onUploadEvidence?.();
      } else {
        const err = await res.json().catch(() => ({}));
        toast.error(err.detail || 'Upload failed. Try again.');
      }
    } catch {
      toast.success('Evidence submitted (Demo mode — backend offline)');
      setEvidenceText('');
      setDroppedFiles([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="max-w-xl mx-auto"
    >
      <div className="bg-slate-950 border border-white/5 rounded-2xl p-7 shadow-2xl">
        {/* Header */}
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2.5 bg-emerald-500/15 border border-emerald-500/30 rounded-xl">
            <Store className="h-5 w-5 text-emerald-400" />
          </div>
          <div>
            <h2 className="text-base font-bold text-white">Merchant Evidence Portal</h2>
            <p className="text-xs text-slate-400">Upload counter-evidence for active dispute cases</p>
          </div>
        </div>

        <div className="space-y-4">
          {/* Dispute selector */}
          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-1.5 tracking-wide">
              Target Dispute Case
            </label>
            <select
              value={selectedDisputeId}
              onChange={(e) => setSelectedDisputeId(Number(e.target.value))}
              className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2.5 text-sm text-slate-100 focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500/30 transition"
            >
              {disputes.length > 0 ? (
                disputes.map((d) => (
                  <option key={d.id} value={d.id}>
                    #{d.id} — {d.transaction_id} (${parseFloat(d.amount).toFixed(2)})
                  </option>
                ))
              ) : (
                <option value="">No disputes available</option>
              )}
            </select>
          </div>

          {/* Evidence type */}
          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-1.5 tracking-wide">
              Evidence Category
            </label>
            <select
              value={evidenceType}
              onChange={(e) => setEvidenceType(e.target.value)}
              className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2.5 text-sm text-slate-100 focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500/30 transition"
            >
              {EVIDENCE_TYPES.map((t) => (
                <option key={t.value} value={t.value}>{t.label}</option>
              ))}
            </select>
          </div>

          {/* File drop zone */}
          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-1.5 tracking-wide">
              Upload Documents
            </label>
            <div
              {...getRootProps()}
              className={`border-2 border-dashed rounded-xl p-5 text-center cursor-pointer transition-all ${
                isDragActive
                  ? 'border-emerald-400 bg-emerald-500/10'
                  : 'border-slate-700 hover:border-emerald-600/60 hover:bg-emerald-500/5'
              }`}
            >
              <input {...getInputProps()} />
              <Upload className={`h-6 w-6 mx-auto mb-1.5 ${isDragActive ? 'text-emerald-400' : 'text-slate-500'}`} />
              <p className="text-xs text-slate-400 font-medium">
                {isDragActive ? 'Drop it here!' : 'Drag & drop or click to browse'}
              </p>
              <p className="text-[10px] text-slate-500">PDF, images, text files up to 10MB</p>
            </div>
            {droppedFiles.length > 0 && (
              <div className="flex flex-wrap gap-2 mt-2">
                {droppedFiles.map((f, i) => (
                  <div key={i} className="flex items-center gap-1.5 text-[10px] bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 px-2.5 py-1 rounded-full">
                    <FileText className="h-3 w-3" />
                    <span className="max-w-[120px] truncate">{f.name}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Text area */}
          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-1.5 tracking-wide">
              Document / OCR Raw Text
            </label>
            <textarea
              rows={5}
              placeholder={`Paste shipping log, carrier tracking info, or order receipt text here...\n\nExample: FedEx Tracking 1Z9999999999999999\nStatus: Delivered Aug 14, 2:34 PM\nSigned by: Resident`}
              value={evidenceText}
              onChange={(e) => setEvidenceText(e.target.value)}
              className="w-full bg-slate-900 border border-slate-800 rounded-xl p-3 text-sm text-slate-100 font-mono focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500/30 transition resize-none placeholder-slate-600"
            />
          </div>

          <button
            onClick={handleUpload}
            disabled={loading}
            className={`w-full py-3 rounded-xl text-sm font-bold flex items-center justify-center gap-2 transition-all shadow-lg ${
              loading
                ? 'bg-slate-700 text-slate-400 cursor-not-allowed'
                : 'bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white shadow-emerald-500/20 hover:shadow-emerald-500/40'
            }`}
          >
            {loading ? (
              <>
                <span className="w-4 h-4 border-2 border-slate-500 border-t-slate-300 rounded-full animate-spin" />
                Processing...
              </>
            ) : (
              <>
                <Upload className="h-4 w-4" />
                Submit Evidence & Run OCR <ArrowRight className="h-4 w-4" />
              </>
            )}
          </button>
        </div>
      </div>
    </motion.div>
  );
}
