import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Upload, FileText, FileImage, Package, UserCheck, Store,
  Truck, Receipt, Hash, Mail, Phone
} from 'lucide-react';
import toast from 'react-hot-toast';

function EntityChip({ label, value, color = 'slate' }) {
  const colorMap = {
    blue: 'bg-blue-500/15 text-blue-300 border-blue-500/30',
    emerald: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
    amber: 'bg-amber-500/15 text-amber-300 border-amber-500/30',
    violet: 'bg-violet-500/15 text-violet-300 border-violet-500/30',
    slate: 'bg-slate-800 text-slate-300 border-slate-700',
  };
  return (
    <span className={`inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded border font-medium font-mono ${colorMap[color]}`}>
      <span className="text-slate-500 font-sans not-mono text-[9px]">{label}:</span>
      {value}
    </span>
  );
}

function EvidenceItem({ item }) {
  const meta = item.parsed_metadata || {};
  const getTypeColor = (type) => {
    if (type === 'SHIPPING_PROOF') return 'emerald';
    if (type === 'RECEIPT') return 'blue';
    if (type === 'POLICY') return 'violet';
    return 'slate';
  };
  const typeColor = getTypeColor(item.evidence_type);
  const TypeIcon = item.evidence_type === 'SHIPPING_PROOF' ? Truck : item.evidence_type === 'RECEIPT' ? Receipt : FileText;

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-slate-900/60 border border-white/5 rounded-xl p-3 space-y-2"
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2 min-w-0">
          <TypeIcon className="h-3.5 w-3.5 text-slate-400 flex-shrink-0" />
          <span className="text-xs font-semibold text-slate-200 truncate">{item.file_name}</span>
        </div>
        <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${
          typeColor === 'emerald' ? 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30' :
          typeColor === 'blue' ? 'bg-blue-500/15 text-blue-400 border-blue-500/30' :
          'bg-violet-500/15 text-violet-400 border-violet-500/30'
        }`}>
          {item.evidence_type}
        </span>
      </div>

      {item.raw_text && (
        <p className="text-[11px] text-slate-400 leading-relaxed bg-slate-950/50 rounded-lg p-2 border border-white/5">
          {item.raw_text.slice(0, 200)}{item.raw_text.length > 200 ? '...' : ''}
        </p>
      )}

      {/* Extracted entities */}
      {Object.keys(meta).length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {meta.tracking_number && <EntityChip label="tracking" value={meta.tracking_number} color="emerald" />}
          {meta.delivery_status && <EntityChip label="status" value={meta.delivery_status} color="emerald" />}
          {meta.amount && <EntityChip label="$" value={meta.amount} color="amber" />}
          {meta.order_number && <EntityChip label="order" value={meta.order_number} color="blue" />}
          {meta.merchant_name && <EntityChip label="merchant" value={meta.merchant_name} color="violet" />}
          {meta.email && <EntityChip label="email" value={meta.email} color="blue" />}
          {meta.document_type_inferred && <EntityChip label="doc" value={meta.document_type_inferred} color="slate" />}
          {meta.confidence_score !== undefined && (
            <EntityChip label="ocr confidence" value={`${(meta.confidence_score * 100).toFixed(0)}%`} color="violet" />
          )}
        </div>
      )}
    </motion.div>
  );
}

function DropZone({ onDrop }) {
  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept: { 'application/pdf': [], 'image/*': [], 'text/plain': [] },
    maxSize: 10 * 1024 * 1024,
  });

  return (
    <div
      {...getRootProps()}
      className={`border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-all duration-200 ${
        isDragActive
          ? 'border-emerald-400 bg-emerald-500/10 scale-[1.02]'
          : isDragReject
          ? 'border-red-500 bg-red-500/10'
          : 'border-slate-700 hover:border-slate-500 bg-slate-900/40 hover:bg-slate-900/60'
      }`}
    >
      <input {...getInputProps()} />
      <Upload className={`h-7 w-7 mx-auto mb-2 ${isDragActive ? 'text-emerald-400' : 'text-slate-500'}`} />
      <p className="text-xs text-slate-300 font-medium">
        {isDragActive ? 'Drop files here...' : 'Drag & drop evidence files'}
      </p>
      <p className="text-[10px] text-slate-500 mt-1">PDF, images, text files up to 10MB</p>
    </div>
  );
}

export default function EvidencePanel({ evidence = [], onUpload }) {
  const [activeTab, setActiveTab] = useState('CUSTOMER');
  const [pendingFiles, setPendingFiles] = useState([]);

  const customerEvidence = evidence.filter((e) => e.submitted_by === 'CUSTOMER');
  const merchantEvidence = evidence.filter((e) => e.submitted_by === 'MERCHANT');
  const displayEvidence = activeTab === 'CUSTOMER' ? customerEvidence : merchantEvidence;

  const handleDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles.length === 0) return;
    setPendingFiles((prev) => [...prev, ...acceptedFiles]);
    toast.success(`${acceptedFiles.length} file(s) queued for upload`);
  }, []);

  const handleSubmitFiles = async () => {
    if (pendingFiles.length === 0) return;
    try {
      await onUpload(pendingFiles);
      setPendingFiles([]);
    } catch (err) {
      toast.error('Upload failed. Please try again.');
    }
  };

  return (
    <div className="bg-slate-950 border border-white/5 rounded-2xl p-5 shadow-2xl space-y-4">
      {/* Tab switcher */}
      <div className="flex gap-1 bg-slate-900 p-1 rounded-xl border border-white/5">
        {[
          { id: 'CUSTOMER', label: 'Customer Evidence', count: customerEvidence.length, color: 'blue' },
          { id: 'MERCHANT', label: 'Merchant Evidence', count: merchantEvidence.length, color: 'emerald' },
        ].map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex-1 py-1.5 px-3 rounded-lg text-xs font-semibold transition-all flex items-center justify-center gap-2 ${
              activeTab === tab.id
                ? tab.color === 'blue'
                  ? 'bg-blue-600/20 text-blue-300 border border-blue-500/30'
                  : 'bg-emerald-600/20 text-emerald-300 border border-emerald-500/30'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            {tab.label}
            <span className={`text-[10px] px-1.5 py-0.5 rounded-full font-bold ${
              activeTab === tab.id
                ? tab.color === 'blue' ? 'bg-blue-500/30' : 'bg-emerald-500/30'
                : 'bg-slate-800'
            }`}>
              {tab.count}
            </span>
          </button>
        ))}
      </div>

      {/* Evidence list */}
      <div className="space-y-2 max-h-64 overflow-y-auto pr-0.5">
        {displayEvidence.length > 0 ? (
          displayEvidence.map((item, i) => <EvidenceItem key={i} item={item} />)
        ) : (
          <p className="text-xs text-slate-500 italic text-center py-4">
            No {activeTab.toLowerCase()} evidence submitted yet.
          </p>
        )}
      </div>

      {/* Dropzone */}
      <DropZone onDrop={handleDrop} />

      {/* Pending files */}
      {pendingFiles.length > 0 && (
        <div className="space-y-2">
          <p className="text-xs text-slate-400 font-semibold">Queued Files:</p>
          <div className="flex flex-wrap gap-2">
            {pendingFiles.map((f, i) => (
              <div key={i} className="flex items-center gap-1.5 bg-slate-800 border border-slate-700 px-2.5 py-1 rounded-full text-xs text-slate-300">
                <FileText className="h-3 w-3 text-slate-400" />
                <span className="max-w-[120px] truncate">{f.name}</span>
                <span className="text-slate-500 text-[10px]">({(f.size / 1024).toFixed(0)}KB)</span>
              </div>
            ))}
          </div>
          <button
            onClick={handleSubmitFiles}
            className="w-full bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold py-2 rounded-lg transition flex items-center justify-center gap-2"
          >
            <Upload className="h-3.5 w-3.5" />
            Upload {pendingFiles.length} File{pendingFiles.length > 1 ? 's' : ''} & Run OCR
          </button>
        </div>
      )}
    </div>
  );
}
