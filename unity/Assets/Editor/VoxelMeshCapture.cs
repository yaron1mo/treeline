using System;
using System.IO;
using Treeline.Render.Voxel;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class VoxelMeshCapture
{
    public static void Capture()
    {
        try
        {
            string[] args = Environment.GetCommandLineArgs();
            string output = "build/shots/voxel-mesh.png";
            for (int i = 0; i + 1 < args.Length; i++) if (args[i] == "-agentOut") output = args[i+1];
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            string recipe = File.ReadAllText(Path.Combine(Application.dataPath, "Data/Voxel/recruit.json"));
            var go = new GameObject("Voxel model");
            go.AddComponent<MeshFilter>().sharedMesh = VoxelMeshBuilder.Build(new VoxelUnit(recipe));
            var shader = Shader.Find("Treeline/VoxelVertexColor");
            if (shader == null) throw new Exception("Voxel shader not found.");
            go.AddComponent<MeshRenderer>().sharedMaterial = new Material(shader);
            var camera = new GameObject("Camera").AddComponent<Camera>();
            camera.orthographic = true; camera.orthographicSize = 25;
            camera.clearFlags = CameraClearFlags.SolidColor; camera.backgroundColor = new Color32(196,178,132,255);
            Vector3 target = new Vector3(0, 19, 0);
            camera.transform.position = target + new Vector3(-0.34f, 0.21f, 0.92f) * 100;
            camera.transform.LookAt(target);
            var rt = new RenderTexture(512, 512, 24);
            camera.targetTexture = rt; camera.Render(); RenderTexture.active = rt;
            var image = new Texture2D(512,512,TextureFormat.RGB24,false);
            image.ReadPixels(new Rect(0,0,512,512),0,0); image.Apply();
            string path = Path.GetFullPath(output); Directory.CreateDirectory(Path.GetDirectoryName(path));
            File.WriteAllBytes(path, image.EncodeToPNG());
            Debug.Log("[VoxelMeshCapture] saved " + path);
            EditorApplication.Exit(0);
        }
        catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
    }
}
