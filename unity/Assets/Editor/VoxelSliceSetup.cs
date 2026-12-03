using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Treeline.Render;

public static class VoxelSliceSetup
{
    public static void Build()
    {
        foreach (string name in new[] { "recruit", "armoured", "commander" })
        {
            var importer = (TextureImporter)AssetImporter.GetAtPath("Assets/Resources/VoxelSlice/" + name + ".png");
            importer.isReadable = true;
            importer.filterMode = FilterMode.Point;
            importer.textureCompression = TextureImporterCompression.Uncompressed;
            importer.SaveAndReimport();
        }
        string pipelinePath = "Assets/Resources/VoxelSlice/SlicePipeline.asset";
        if (AssetDatabase.LoadAssetAtPath<UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset>(pipelinePath) == null)
        {
            var type = typeof(UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset);
            var method = type.GetMethod("CreateRendererAsset", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static);
            var renderer = (UnityEngine.Rendering.Universal.ScriptableRendererData)method.Invoke(null, new object[] { pipelinePath, UnityEngine.Rendering.Universal.RendererType.UniversalRenderer, true, "Renderer" });
            var pipeline = UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset.Create(renderer);
            pipeline.shadowDistance = 500;
            AssetDatabase.CreateAsset(pipeline, pipelinePath);
        }
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        new GameObject("VoxelSlice").AddComponent<VoxelSlice>();
        EditorSceneManager.SaveScene(scene, "Assets/Scenes/VoxelSlice.unity");
        AssetDatabase.SaveAssets();
        EditorApplication.Exit(0);
    }
}
