using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

// An isolated editor prototype. Coordinates are in model voxels.
public sealed class VoxelRecruitPreview : EditorWindow
{
    const int Size = 112;
    const string Source = "../docs/design/visual/approved/recruit/final/straight-ready-01.png";
    struct Cell { public int x, y, z; public Color color; }
    readonly List<Cell> cells = new List<Cell>();
    readonly Color32[] pixels = new Color32[Size * Size];
    readonly float[] depth = new float[Size * Size];
    Texture2D frame;
    double start, impact = -1;
    int side;
    float angle = 18;
    string error;

    [MenuItem("Treeline/Art/Voxel Recruit")]
    static void Open() => GetWindow<VoxelRecruitPreview>("Voxel Recruit");

    void OnEnable()
    {
        frame = new Texture2D(Size, Size, TextureFormat.RGBA32, false);
        frame.filterMode = FilterMode.Point;
        string path = Path.GetFullPath(Path.Combine(Application.dataPath, "..", Source));
        if (!File.Exists(path)) { error = "Missing approved recruit: " + path; return; }
        var image = new Texture2D(2, 2);
        image.LoadImage(File.ReadAllBytes(path));
        cells.Clear();
        for (int y = 0; y < 54; y++)
        for (int x = -18; x < 18; x++)
        {
            Color skin = image.GetPixel(40 + x, y + 6);
            if (skin.a < .5f) continue;
            int radius = Mathf.Max(1, Mathf.RoundToInt((y < 14 ? 4 : 8) *
                Mathf.Sqrt(Mathf.Max(.08f, 1 - x * x / 340f))));
            for (int z = -radius; z <= radius; z++)
            {
                bool inside = Mathf.Abs(z) < radius - 1 && Mathf.Abs(x) < 11 && y > 11;
                bool bone = Mathf.Abs(x) <= 2 && Mathf.Abs(z + 1) <= 2 ||
                    y % 6 < 2 && Mathf.Abs(x) < 8 && Mathf.Abs(z) <= 1;
                Color material = inside ? (bone ? new Color(.78f,.72f,.55f) :
                    x < 0 ? new Color(.32f,.34f,.23f) : new Color(.32f,.23f,.18f)) : skin;
                cells.Add(new Cell { x=x, y=y, z=z, color=material });
            }
        }
        DestroyImmediate(image);
        ResetPose();
    }

    void OnDisable() { if (frame) DestroyImmediate(frame); }
    void ResetPose() { start = EditorApplication.timeSinceStartup; impact = -1; }
    void Hit(int direction) { side = direction; impact = EditorApplication.timeSinceStartup; }
    void OnInspectorUpdate() => Repaint();

    void OnGUI()
    {
        if (error != null) { EditorGUILayout.HelpBox(error, MessageType.Error); return; }
        GUILayout.BeginHorizontal();
        if (GUILayout.Button("Hit from left")) Hit(1);
        if (GUILayout.Button("Hit from right")) Hit(-1);
        if (GUILayout.Button("Walk again")) ResetPose();
        GUILayout.EndHorizontal();
        angle = EditorGUILayout.Slider("View angle", angle, -70, 70);
        Rect area = GUILayoutUtility.GetRect(1, 10000, 1, 10000);
        if (Event.current.type != EventType.Repaint) return;
        RenderPose();
        GUI.DrawTexture(area, frame, ScaleMode.ScaleToFit);
    }

    void RenderPose()
    {
        double now = EditorApplication.timeSinceStartup;
        float age = impact < 0 ? -1 : (float)(now - impact);
        float walk = Mathf.Sin((float)((impact < 0 ? now : impact) - start) * 8);
        float fall = age < 0 ? 0 : Mathf.Clamp01((age - .12f) / .48f);
        float tilt = side * fall * fall * 1.48f;
        float az = angle * Mathf.Deg2Rad;
        float cs = Mathf.Cos(az), sn = Mathf.Sin(az), ct = Mathf.Cos(tilt), st = Mathf.Sin(tilt);
        for (int i=0; i<pixels.Length; i++) { pixels[i]=new Color32(52,54,49,255); depth[i]=float.NegativeInfinity; }
        foreach (Cell c in cells)
        {
            float x=c.x, y=c.y, z=c.z;
            float leg = x < 0 ? -walk : walk;
            if (y < 14) z += leg * 3 * (1-y/14);
            float edge = 20 + side*x*.48f + 2.4f*Mathf.Sin(x*.83f + z*.61f);
            if (age >= 0 && y > edge)
            {
                // Three small clusters persist briefly as debris.
                int group = Mathf.FloorToInt((x+18)/8);
                if (y < 31 || y > 35 || group%2 == 0 || age > .52f) continue;
                x += side*(16+group*4)*age;
                y = Mathf.Max(1,y+13*age-155*age*age);
            }
            else
            {
                float oldX=x;
                x=x*ct+y*st;
                y=Mathf.Max(1,y*ct-oldX*st);
            }
            float u=x*cs+z*sn, v=z*cs-x*sn;
            float screenY=y*.90f-v*.44f;
            int px=Mathf.RoundToInt(54+u), py=Mathf.RoundToInt(22+screenY);
            float d=v*.90f+y*.44f;
            float shade=.74f+.22f*Mathf.Clamp01((z+8)/16)+.09f*Mathf.Clamp01(y/54);
            Color col=c.color*shade; col.a=1;
            for (int j=0;j<2;j++) for(int k=0;k<2;k++)
            {
                int xx=px+k, yy=py+j;
                if(xx<0 || xx>=Size || yy<0 || yy>=Size) continue;
                int index=yy*Size+xx;
                if(d<=depth[index]) continue;
                depth[index]=d; pixels[index]=col;
            }
        }
        frame.SetPixels32(pixels); frame.Apply(false);
    }
}
