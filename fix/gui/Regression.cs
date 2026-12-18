// Exercises the real x86 WinForms assembly in a clean directory containing a fake helper.
// The form is never shown. Its login, Steam, and refresh timers stay off.
using System;
using System.Diagnostics;
using System.Reflection;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;
using IdleMasterExtended;
using Timer = System.Windows.Forms.Timer;

static class Regression
{
    const BindingFlags Flags = BindingFlags.Instance | BindingFlags.NonPublic;
    static T Field<T>(frmMain f, string name) =>
        (T)typeof(frmMain).GetField(name, Flags).GetValue(f);
    static bool Rotating(frmMain f) => Field<CancellationTokenSource>(f, "rotation") != null;
    static void Trace(frmMain f, string point)
    {
        Console.WriteLine("{0}: gen={1} timer={2} rotation={3} games={4} idle={5} current={6}",
            point, Field<int>(f, "idleGeneration"), Field<Timer>(f, "tmrCardDropCheck").Enabled,
            Rotating(f), f.AllBadges.Count, f.AllBadges.FindAll(b => b.InIdle).Count,
            f.CurrentBadge == null ? "-" : f.CurrentBadge.StringId);
    }
    static object Call(frmMain f, string name, params object[] args) =>
        typeof(frmMain).GetMethod(name, Flags).Invoke(f, args);
    static void Assert(bool ok, string description)
    {
        if (!ok) throw new Exception(description);
        Console.WriteLine("PASS " + description);
    }
    static void Pump(Func<bool> done)
    {
        var clock = Stopwatch.StartNew();
        while (!done())
        {
            if (clock.Elapsed.TotalSeconds > 24) throw new TimeoutException();
            Application.DoEvents();
            Thread.Sleep(15);
        }
    }
    static void Finish(Task t) { Pump(() => t.IsCompleted); t.GetAwaiter().GetResult(); }
    static Badge Make(int id) => new Badge(id.ToString(), "Demo", "2", "1.0");
    static void Reset(frmMain f)
    {
        Call(f, "RestartAfterSettingsChange");
        Assert(Field<Timer>(f,"tmrReadyToGo").Enabled && f.AllBadges.Count == 0 &&
            f.CurrentBadge == null && f.ReloadCount == 0 && !Field<Timer>(f,"tmrStartNext").Enabled,
            "settings discard old selection, reset retries and arm a single reload");
        Field<Timer>(f,"tmrReadyToGo").Stop();
    }
    [STAThread]
    static int Main()
    {
        try {
            Application.SetUnhandledExceptionMode(UnhandledExceptionMode.ThrowException);
            SynchronizationContext.SetSynchronizationContext(new WindowsFormsSynchronizationContext());
            Run();
            return 0;
        } catch (Exception ex) {
            Console.Error.WriteLine(ex.ToString());
            return 1;
        }
    }

    static void Run()
    {
        using (var f = new frmMain())
        {
            foreach (var name in new[]{"tmrReadyToGo","tmrCheckSteam","tmrCheckCookieData"})
                Field<Timer>(f,name).Stop();
            try
            {
                var old = Make(2524850);
                f.AllBadges.Add(old);
                var pending = (Task)Call(f,"StartSoloIdleFastMode");
                f.ReloadCount = 1;
                Field<Timer>(f,"tmrStartNext").Start();
                Reset(f);
                var current = Make(20);
                f.AllBadges.Add(current);
                f.StartSoloIdle(current);
                Finish(pending);
                Assert(current.InIdle && !old.InIdle && f.CurrentBadge == current,
                    "settings during initial wait cannot interrupt the replacement");

                Reset(f);
                f.AllBadges.Add(old);
                f.AllBadges.Add(Make(3));
                pending = (Task)Call(f,"StartSoloIdleFastMode");
                Pump(() => (old.InIdle && f.CurrentBadge == old && f.TimeLeft <= 5) || pending.IsCompleted);
                if (pending.IsCompleted) pending.GetAwaiter().GetResult();
                Console.WriteLine("Solo timer active={0} rotating={1} remaining={2} pending={3}",
                    Field<Timer>(f,"tmrCardDropCheck").Enabled,Rotating(f),f.TimeLeft,pending.Status);
                Assert(old.InIdle && f.TimeLeft > 0 && Rotating(f) &&
                    Field<Timer>(f,"tmrCardDropCheck").Enabled, "started first solo pass");
                f.TimeLeft = 0;
                Call(f,"tmrCardDropCheck_Tick", f, EventArgs.Empty);
                Assert(Field<Timer>(f,"tmrCardDropCheck").Enabled, "timer does not reenter during solo delay");
                Reset(f);
                var next = Make(70);
                f.AllBadges.Add(next);
                f.StartSoloIdle(next);
                Finish(pending);
                Assert(next.InIdle && !old.InIdle && f.CurrentBadge == next,
                    "clearing and repopulating during enumeration leaves the new game running");
                Assert(!System.IO.File.Exists("error.log"), "no cover error log");
                Reset(f);
                f.AllBadges.Add(Make(71));
                pending = (Task)Call(f,"StartSoloIdleFastMode");
                Trace(f, "before pause");
                f.StopIdle();
                Trace(f, "after pause");
                Finish(pending);
                Trace(f, "after finishing the cancelled task");
                Assert(!f.AllBadges[0].InIdle && !Field<Timer>(f,"tmrCardDropCheck").Enabled &&
                    !Rotating(f), "pause stays paused");
                Reset(f);
                f.AllBadges.Add(Make(72));
                f.AllBadges.Add(Make(73));
                pending = (Task)Call(f,"StartSoloIdleFastMode");
                Finish(pending);
                Trace(f, "normal pass");
                Assert(f.AllBadges[0].InIdle && f.AllBadges[1].InIdle && f.CurrentBadge == null &&
                    !Rotating(f), "normal cycle returns to multi mode");
            }
            finally { f.StopIdle(); }
        }
    }
}
