export interface ExportPDFOptions {
  filename: string;
  onProgress?: (stage: string) => void;
}

export async function exportReportPDF(
  element: HTMLElement,
  options: ExportPDFOptions
): Promise<void> {
  const { filename, onProgress } = options;

  onProgress?.("正在渲染页面内容...");

  await new Promise((r) => setTimeout(r, 500));

  onProgress?.("正在生成 PDF...");

  const html2pdfModule = await import("html2pdf.js");
  const html2pdf = html2pdfModule.default;

  const opt = {
    margin: [10, 8, 10, 8],
    filename,
    image: { type: "jpeg", quality: 0.95 },
    html2canvas: {
      scale: 2,
      useCORS: true,
      logging: false,
      backgroundColor: "#ffffff",
    },
    jsPDF: {
      unit: "mm" as const,
      format: "a4" as const,
      orientation: "portrait" as const,
    },
    pagebreak: {
      mode: ["css", "legacy"] as string[],
      before: ".pdf-page-break",
    },
  };

  await html2pdf().set(opt).from(element).save();

  onProgress?.("PDF 已下载");
}

export function generatePDFFilename(ticker: string, companyName: string): string {
  const date = new Date().toISOString().slice(0, 10);
  const safeName = companyName.replace(/[/\\?%*:|"<>]/g, "");
  return `${ticker}_${safeName}_分析报告_${date}.pdf`;
}
