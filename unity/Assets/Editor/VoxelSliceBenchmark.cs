using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class VoxelSliceBenchmark
{
    public static void Run()
    {
        Debug.Log("[VoxelBench] target=" + EditorUserBuildSettings.activeBuildTarget + " editor=" + Application.unityVersion);
        Application.logMessageReceived += OnLog;
        EditorSceneManager.OpenScene("Assets/Scenes/VoxelSlice.unity");
        EditorApplication.EnterPlaymode();
    }

    static void OnLog(string message, string stack, LogType type)
    {
        if (message == "[VoxelBench] complete") EditorApplication.Exit(0);
    }
}
