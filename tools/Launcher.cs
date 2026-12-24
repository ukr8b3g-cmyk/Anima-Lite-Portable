using System;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Windows.Forms;
using System.Reflection;

[assembly: AssemblyTitle("Anima Lite")]
[assembly: AssemblyProduct("Anima Lite")]
[assembly: AssemblyVersion("0.1.0.0")]
internal static class Launcher
{
    [STAThread]
    private static int Main(string[] args)
    {
        var home = AppDomain.CurrentDomain.BaseDirectory;
        try
        {
            if ((args.Length == 2 || args.Length == 3) && args[0] == "--folder")
            {
                Application.EnableVisualStyles();
                using (var picker = new FolderBrowserDialog())
                {
                    string language = args.Length == 3 ? args[2] : "auto";
                    if (language == "auto")
                        language = System.Globalization.CultureInfo.CurrentUICulture.TwoLetterISOLanguageName;
                    picker.Description = language == "ja" ? "フォルダーを選択してください" : "Select a folder";
                    if (Directory.Exists(args[1])) picker.SelectedPath = args[1];
                    if (picker.ShowDialog() == DialogResult.OK)
                    {
                        byte[] result = Encoding.UTF8.GetBytes(picker.SelectedPath);
                        using (Stream output = Console.OpenStandardOutput()) output.Write(result, 0, result.Length);
                    }
                }
                return 0;
            }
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
                    throw new Exception("Extract the entire ZIP before starting Anima Lite.\nZIPをすべて展開してから起動してください。\n" +
                        message.Substring(Math.Max(0, message.Length - 450)));
            }
            return 0;
        }
        catch (Exception error)
        {
            MessageBox.Show(error.Message, "Anima Lite",MessageBoxButtons.OK,MessageBoxIcon.Error);
            return 1;
        }
    }
}
