using System;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Windows.Forms;
using System.Reflection;
using System.Runtime.InteropServices;

[assembly: AssemblyTitle("Anima Lite Portable")]
[assembly: AssemblyProduct("Anima Lite Portable")]
[assembly: AssemblyVersion("0.3.0.0")]
[assembly: AssemblyInformationalVersion("0.3.0")]
internal static class Launcher
{
    [DllImport("user32.dll")]
    private static extern IntPtr GetForegroundWindow();

    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    private static extern int GetWindowText(IntPtr window, StringBuilder text, int count);

    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    private static extern IntPtr SendMessage(IntPtr window, int message, IntPtr wParam, string path);

    private delegate int BrowseCallback(IntPtr window, int message, IntPtr item, IntPtr data);

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    private struct BrowseInfo
    {
        public IntPtr Owner, Root, DisplayName;
        public string Title;
        public uint Flags;
        public BrowseCallback Callback;
        public IntPtr Data;
        public int Image;
    }

    [DllImport("shell32.dll", CharSet = CharSet.Unicode)]
    private static extern IntPtr SHBrowseForFolder(ref BrowseInfo info);

    [DllImport("shell32.dll", CharSet = CharSet.Unicode, ExactSpelling = true)]
    private static extern bool SHGetPathFromIDListEx(IntPtr item, StringBuilder path, uint length, uint flags);

    private static int PickFolder(string initial, string language)
    {
        // Edge owns the UI. The short-lived picker process has no active window
        // of its own. Pass Edge's HWND to the Shell, without subclassing Edge.
        IntPtr owner = GetForegroundWindow();
        var title = new StringBuilder(256);
        GetWindowText(owner, title, title.Capacity);
        string caption = title.ToString();
        if (owner == IntPtr.Zero || !(caption.StartsWith("Anima Lite Portable · 非公式UI", StringComparison.Ordinal)
            || caption.StartsWith("Anima Lite Portable · Unofficial UI", StringComparison.Ordinal)))
            return 2; // The user switched apps while the helper was starting.

        if (language == "auto")
            language = System.Globalization.CultureInfo.CurrentUICulture.TwoLetterISOLanguageName;
        var info = new BrowseInfo();
        info.Owner = owner;
        info.Title = language == "ja" ? "フォルダーを選択してください" : "Select a folder";
        info.Flags = 0x0001 | 0x0050; // BIF_RETURNONLYFSDIRS | BIF_USENEWUI (includes path entry)
        info.Callback = delegate(IntPtr window, int message, IntPtr item, IntPtr data)
        {
            if (message == 1 && !String.IsNullOrEmpty(initial)) // BFFM_INITIALIZED
                SendMessage(window, 0x467, new IntPtr(1), initial); // BFFM_SETSELECTIONW
            return 0;
        };
        Application.EnableVisualStyles();
        Application.OleRequired();
        info.DisplayName = Marshal.AllocCoTaskMem(260 * sizeof(char));
        IntPtr selected = IntPtr.Zero;
        try
        {
            selected = SHBrowseForFolder(ref info);
            if (selected == IntPtr.Zero) return 0;
            var path = new StringBuilder(32768);
            if (!SHGetPathFromIDListEx(selected, path, (uint)path.Capacity, 0)) return 1;
            byte[] result = Encoding.UTF8.GetBytes(path.ToString());
            using (Stream output = Console.OpenStandardOutput()) output.Write(result, 0, result.Length);
            return 0;
        }
        finally
        {
            Marshal.FreeCoTaskMem(selected);
            Marshal.FreeCoTaskMem(info.DisplayName);
        }
    }

    [STAThread]
    private static int Main(string[] args)
    {
        var home = AppDomain.CurrentDomain.BaseDirectory;
        try
        {
            if ((args.Length == 2 || args.Length == 3) && args[0] == "--folder")
                return PickFolder(args[1], args.Length == 3 ? args[2] : "auto");
            var start = new ProcessStartInfo(Path.Combine(home,@"runtime\pythonw.exe"),
                @"-I -B -X utf8 app\anima_lite.py");
            start.WorkingDirectory = home;
            start.UseShellExecute = false;
            start.RedirectStandardError = true;
            start.CreateNoWindow = true;
            using (var app = Process.Start(start))
            {
                var message = app.StandardError.ReadToEnd();
                app.WaitForExit();
                if (app.ExitCode != 0)
                    throw new Exception("Extract the entire ZIP before starting Anima Lite Portable.\nZIPをすべて展開してから起動してください。\n" +
                        message.Substring(Math.Max(0, message.Length - 450)));
            }
            return 0;
        }
        catch (Exception error)
        {
            if (args.Length > 0 && args[0] == "--folder") return 1;
            MessageBox.Show(error.Message, "Anima Lite Portable",MessageBoxButtons.OK,MessageBoxIcon.Error);
            return 1;
        }
    }
}
