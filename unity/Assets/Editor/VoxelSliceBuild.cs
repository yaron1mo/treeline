using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

public static class VoxelSliceBuild
{
    public static void BuildAndroid()
    {
        string output = Path.GetFullPath("build/Android/VoxelSlice.apk");
        Directory.CreateDirectory(Path.GetDirectoryName(output));
        var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions {
            scenes = new[] { "Assets/Scenes/VoxelSlice.unity" }, locationPathName = output,
            target = BuildTarget.Android, options = BuildOptions.Development
        });
        Debug.Log("[VoxelSliceBuild] " + report.summary.result + " " + output);
        if (Application.isBatchMode) EditorApplication.Exit(report.summary.result == BuildResult.Succeeded ? 0 : 1);
    }
}
