// Test double, compiled only in a temporary directory, never distributed as a helper.
internal static class FakeIdle
{
    static void Main() { System.Threading.Thread.Sleep(45000); }
}
