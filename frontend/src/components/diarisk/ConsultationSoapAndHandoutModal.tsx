import { useState, type FC } from 'react';
import type { CompletePatientDatasetRecord } from './types';
import { X, Copy, Check, FileText, Send, Sparkles } from 'lucide-react';

interface ConsultationSoapAndHandoutModalProps {
  isOpen: boolean;
  onClose: () => void;
  record: CompletePatientDatasetRecord;
  defaultTab?: 'soap' | 'whatsapp';
}

export const ConsultationSoapAndHandoutModal: FC<ConsultationSoapAndHandoutModalProps> = ({
  isOpen,
  onClose,
  record,
  defaultTab = 'soap',
}) => {
  const [activeTab, setActiveTab] = useState<'soap' | 'whatsapp'>(defaultTab);
  const [copied, setCopied] = useState(false);

  if (!isOpen) return null;

  const { profile, riskOverview, glucoseVariability, medications } = record;

  // Generate Doctor SOAP Note
  const soapNote = `MIND-DM CLINICAL CONSULTATION NOTE
PATIENT: ${profile.name} (Age: ${profile.age}y, ${profile.gender} | UHID: ${profile.uhid})
DATE: ${profile.lastVisitDate} | ATTENDING: ${profile.primaryDiabetologist}
CLINIC: ${profile.clinicName}

SUBJECTIVE (S):
- 56-year-old male with Type 2 Diabetes Mellitus x 8 years presenting for routine outpatient follow-up.
- Reports occasional midday missed doses of Glimepiride. Denies acute hypoglycemic symptoms (shakiness, diaphoresis).
- No visual blurring or lower extremity numbness reported.

OBJECTIVE (O):
- Vitals: BP 138/84 mmHg | Pulse 74 bpm | BMI 28.4 kg/m² (Overweight)
- Glycemic Status: Current HbA1c 8.2% (Target < 7.0%) | Mean Glucose: ${glucoseVariability.meanGlucose} mg/dL | CV: ${glucoseVariability.cvPercent}% (High Variability)
- Time in Range (TIR): ${glucoseVariability.inRangePercent}% In-Range | ${glucoseVariability.highPercent}% High (>180) | ${glucoseVariability.lowPercent}% Low (<70)
- Renal Function: eGFR 64 mL/min/1.73m² (CKD G2) | UACR 48 mg/g (Microalbuminuria)
- Active Regimen:
${medications.map((m) => `  * ${m.name} ${m.dose} (Adherence: ${m.adherencePercent}%, Response: ${m.responseIndicator})`).join('\n')}

ASSESSMENT (A):
- T2DM with sub-optimal glycemic control (HbA1c 8.2%) and high glycemic variability (CV 38%).
- DiaRisk AI Calibrated 30-Day Deterioration Risk: ${riskOverview.overallRiskPercent}% (HIGH).
- Primary Risk Accelerators: Glimepiride adherence lag (+18.4%), Glucose swings (+14.2%).
- Protective Factors: SGLT2i Empagliflozin in regimen, preserved renal filtration (eGFR 64).

PLAN (P):
1. Pharmacotherapy:
   - Continue Metformin 1000 mg/day ER after dinner.
   - Titrate Empagliflozin to 25 mg/day morning for enhanced glycemic and cardiorenal protection.
   - Glimepiride 2 mg/day: reinforce adherence with morning meal.
2. Lifestyle & Nutrition:
   - Dinner carbohydrate portion control: limit to 1 roti or 1/2 cup rice; increase salad/dal.
   - Brisk walk 20 minutes post-dinner to blunt nocturnal spike.
3. Monitoring & Follow-Up:
   - Paired SMBG (Fasting & Post-Prandial) 2x weekly.
   - Repeat HbA1c, renal panel, and lipid profile in 3 months (${profile.nextVisitDate}).

DISCLAIMER: Non-Device CDS (US FDA 520(o) / CDSCO MDR 2017). Attending RMP retains 100% final clinical authority.`;

  // Generate WhatsApp Handout (Bilingual Hindi & English)
  const whatsappHandout = `🩺 *APOLLO SUGAR CLINIC — PATIENT CARE PLAN*
Patient: *${profile.name}* (UHID: ${profile.uhid})
Doctor: *${profile.primaryDiabetologist}*
Date: ${profile.lastVisitDate}

----------------------------------------
🇮🇳 *HINDI INSTRUCTIONS (हिंदी में निर्देश):*

💊 *1. DAWAI KA NIYAM (दवाइयों का सही समय):*
• *Metformin 1000mg:* Raat ke khane ke baad (1 goli).
• *Glimepiride 2mg:* Subah nashte se 15 min pehle (1 goli) - bilkul na chhorein!
• *Empagliflozin 10mg:* Subah nashte ke baad (1 goli) paryapt paani ke sath.

🥗 *2. KHAAN-PAAN AUR DINCHARYA (आहार और दिनचर्या):*
• Raat ke khane mein chawal ya roti kam karein (sirf 1 roti ya aadha katori chawal).
• Khane se pehle katori bhar kheera/tamatar salad ya daal zaroor lein.
• Raat ke khane ke 20 minute baad tez kadmon se chalein (Brisk Walk).

🩸 *3. SUGAR CHECK SCHEDULE (जांच का समय):*
• Hafte mein 2 din (Somwar aur Guruwar) subah khali pet aur nashte ke 2 ghante baad sugar check karein.
• Target: Khali pet (80-130) | Khane ke baad (< 180).

⚠️ *4. KHATRE KE NISHAAN (सावधानी):*
• Agar chakkar aaye, paseena chhoote ya hath kaanpe, toh turant 3 chammach cheeni ya aadha glass juice lein aur clinic ko call karein.

📅 *Next Visit:* ${profile.nextVisitDate} ko dobara dikhane aayein.

----------------------------------------
🇬🇧 *ENGLISH SUMMARY:*
• Take morning medications strictly before breakfast.
• Limit evening carbohydrates and walk 20 minutes post-dinner.
• Check paired fasting/post-meal blood glucose twice a week.
• Emergency contact for hypoglycemia (< 70 mg/dL): Clinic helpline.`;

  const currentText = activeTab === 'soap' ? soapNote : whatsappHandout;

  const handleCopy = () => {
    navigator.clipboard.writeText(currentText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2500);
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-900/70 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="bg-white rounded-xl shadow-2xl border border-slate-200 w-full max-w-2xl overflow-hidden animate-fadeIn flex flex-col max-h-[85vh]">
        {/* Header */}
        <div className="bg-slate-900 text-white px-5 py-3.5 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-blue-600/30 border border-blue-400/40 flex items-center justify-center">
              <Sparkles className="w-4 h-4 text-blue-300" />
            </div>
            <div>
              <h3 className="text-sm font-bold flex items-center gap-2">
                <span>1-Click Clinical Note & Bilingual Patient Handout</span>
                <span className="text-[10px] bg-blue-500/30 text-blue-200 px-2 py-0.5 rounded font-mono">
                  Superpower #6
                </span>
              </h3>
              <p className="text-[11px] text-slate-400">
                Instant EMR documentation & WhatsApp-ready patient communication
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="w-7 h-7 rounded-full bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white flex items-center justify-center transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Tab Switcher */}
        <div className="bg-slate-100 px-5 pt-2 border-b border-slate-200 flex gap-2">
          <button
            onClick={() => {
              setActiveTab('soap');
              setCopied(false);
            }}
            className={`px-4 py-2 text-xs font-bold rounded-t-lg transition-colors flex items-center gap-1.5 ${
              activeTab === 'soap'
                ? 'bg-white text-slate-900 border-t-2 border-blue-600 shadow-2xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <FileText className="w-3.5 h-3.5 text-blue-600" />
            <span>Doctor EMR SOAP Note</span>
          </button>

          <button
            onClick={() => {
              setActiveTab('whatsapp');
              setCopied(false);
            }}
            className={`px-4 py-2 text-xs font-bold rounded-t-lg transition-colors flex items-center gap-1.5 ${
              activeTab === 'whatsapp'
                ? 'bg-white text-emerald-800 border-t-2 border-emerald-600 shadow-2xs'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <Send className="w-3.5 h-3.5 text-emerald-600" />
            <span>WhatsApp Handout (Hindi / English)</span>
          </button>
        </div>

        {/* Content Box */}
        <div className="p-4 flex-1 overflow-y-auto">
          <pre className="w-full h-full p-4 rounded-lg bg-slate-900 text-slate-100 font-mono text-xs leading-relaxed overflow-x-auto whitespace-pre-wrap select-all">
            {currentText}
          </pre>
        </div>

        {/* Footer */}
        <div className="bg-slate-50 px-5 py-3 border-t border-slate-200 flex items-center justify-between">
          <span className="text-[11px] text-slate-500">
            {activeTab === 'soap'
              ? 'Ready to paste into Apollo/Manipal EMR'
              : 'Formatted for direct pasting into WhatsApp Business'}
          </span>

          <div className="flex items-center gap-2">
            <button
              onClick={onClose}
              className="px-3.5 py-1.5 rounded-md font-semibold text-xs text-slate-600 hover:text-slate-900"
            >
              Close
            </button>
            <button
              onClick={handleCopy}
              className={`px-4 py-2 rounded-md font-bold text-xs text-white shadow-sm flex items-center gap-1.5 transition-all ${
                copied ? 'bg-emerald-700' : 'bg-blue-600 hover:bg-blue-500'
              }`}
            >
              {copied ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
              <span>{copied ? 'Copied to Clipboard!' : 'Copy to Clipboard'}</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
