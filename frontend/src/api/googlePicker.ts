// Google's own file chooser. With the drive.file scope, the app can only reach files the
// teacher picks here (or files it created itself), so this is the only way to name a source.

export interface PickerConfig {
  apiKey: string;
  appId: string;
  accessToken: string;
}

export interface PickedSource {
  spreadsheetId: string;
  folderId: string;
}

const SHEET_MIME = "application/vnd.google-apps.spreadsheet";
const FOLDER_MIME = "application/vnd.google-apps.folder";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Loose = any;

let loading: Promise<void> | null = null;

function loadPicker(): Promise<void> {
  if (loading) return loading;
  loading = new Promise<void>((resolve, reject) => {
    const fail = () => {
      loading = null;
      reject(new Error("無法載入 Google 選檔器，請確認網路後再試。"));
    };
    const script = document.createElement("script");
    script.src = "https://apis.google.com/js/api.js";
    script.async = true;
    script.onload = () => (window as Loose).gapi.load("picker", { callback: () => resolve(), onerror: fail });
    script.onerror = fail;
    document.head.appendChild(script);
  });
  return loading;
}

function pickOne(config: PickerConfig, kind: "sheet" | "folder"): Promise<string | null> {
  const picker = (window as Loose).google.picker;
  const view =
    kind === "sheet"
      ? new picker.DocsView(picker.ViewId.SPREADSHEETS).setMimeTypes(SHEET_MIME)
      : new picker.DocsView(picker.ViewId.FOLDERS).setIncludeFolders(true).setSelectFolderEnabled(true).setMimeTypes(FOLDER_MIME);
  return new Promise((resolve) => {
    new picker.PickerBuilder()
      .setTitle(kind === "sheet" ? "選擇原生 Google 試算表學習單" : "選擇放快照與完成版的資料夾（請用未公開的資料夾）")
      .setDeveloperKey(config.apiKey)
      .setAppId(config.appId)
      .setOAuthToken(config.accessToken)
      .addView(view)
      .setCallback((data: Loose) => {
        if (data.action === picker.Action.PICKED) resolve(data[picker.Response.DOCUMENTS][0][picker.Document.ID]);
        else if (data.action === picker.Action.CANCEL) resolve(null);
      })
      .build()
      .setVisible(true);
  });
}

export async function chooseSheetAndFolder(config: PickerConfig): Promise<PickedSource | null> {
  await loadPicker();
  const spreadsheetId = await pickOne(config, "sheet");
  if (!spreadsheetId) return null;
  const folderId = await pickOne(config, "folder");
  if (!folderId) return null;
  return { spreadsheetId, folderId };
}
