using System.Collections;
using System.Collections.Generic;
using Treeline.Render.Voxel;
using UnityEngine;

namespace Treeline.Render
{
    /// <summary>Visual test of a voxel crowd. It does not use the battle simulation.</summary>
    public sealed class VoxelSlice : MonoBehaviour
    {
        sealed class Attacker
        {
            public Transform Root;
            public float Speed;
            public float Phase;
        }
        readonly List<Attacker> attackers = new List<Attacker>();
        readonly Mesh[][] templates = new Mesh[3][];
        Material voxelMaterial;
        UnitSpriteAtlas atlas;
        Camera view;

        UnityEngine.Rendering.RenderPipelineAsset oldPipeline;

        void Awake()
        {
            oldPipeline = QualitySettings.renderPipeline;
            QualitySettings.renderPipeline = Resources.Load<UnityEngine.Rendering.RenderPipelineAsset>("VoxelSlice/SlicePipeline");
        }

        void OnDestroy() { QualitySettings.renderPipeline = oldPipeline; }

        IEnumerator Start()
        {
            Application.targetFrameRate = 60;
            var cam = new GameObject("Slice camera");
            cam.tag = "MainCamera";
            view = cam.AddComponent<Camera>();
            var fieldObject = new GameObject("Forest belts source");
            var field = fieldObject.AddComponent<BattlefieldPreview>();
            yield return null;
            var fieldTexture = field.FieldTexture;
            if (fieldTexture == null) { Debug.LogError("VoxelSlice: field texture is missing"); yield break; }
            fieldObject.SetActive(false);
            SetCamera();
            RenderSettings.ambientLight = new Color(.48f, .48f, .42f);
            var sunObject = new GameObject("Low sun");
            sunObject.transform.rotation = Quaternion.Euler(25, -40, 0);
            var sun = sunObject.AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.intensity = 1.2f;
            sun.shadows = LightShadows.Hard;
            RenderSettings.sun = sun;
            var shader = Resources.Load<Shader>("VoxelSlice/VoxelSlice");
            voxelMaterial = new Material(shader) { enableInstancing = true };
            var ground = GameObject.CreatePrimitive(PrimitiveType.Quad);
            ground.name = "Forest belts";
            ground.transform.SetPositionAndRotation(Vector3.zero, Quaternion.Euler(90, 0, 0));
            ground.transform.localScale = new Vector3(200, 400, 1);
            var terrainMaterial = new Material(shader) { mainTexture = fieldTexture };
            ground.GetComponent<MeshRenderer>().sharedMaterial = terrainMaterial;
            BuildTemplates();
            BuildDefenders();
            SetCount(100);
        }

        void SetCamera()
        {
            view.orthographic = true;
            view.orthographicSize = 215;
            view.transform.position = new Vector3(0, 370, -260);
            view.transform.rotation = Quaternion.Euler(55, 0, 0);
            view.backgroundColor = new Color(.2f, .24f, .17f);
            view.clearFlags = CameraClearFlags.SolidColor;
        }

        void BuildTemplates()
        {
            string[] names = { "recruit", "armoured", "commander" };
            for (int i = 0; i < names.Length; i++)
            {
                var tex = Resources.Load<Texture2D>("VoxelSlice/" + names[i]);
                var colors = tex.GetPixels32();
                uint[] pixels = new uint[colors.Length];
                for (int y = 0; y < tex.height; y++) for (int x = 0; x < tex.width; x++)
                {
                    var c = colors[(tex.height - 1 - y) * tex.width + x];
                    pixels[y * tex.width + x] = (uint)(c.r | c.g << 8 | c.b << 16 | c.a << 24);
                }
                var unit = new VoxelUnit(pixels, tex.width, tex.height);
                var pieces = unit.CopyPieces();
                templates[i] = new Mesh[pieces.Length];
                for (int p = 0; p < pieces.Length; p++) templates[i][p] = VoxelMesh.Build(pieces[p]);
            }
        }

        void BuildDefenders()
        {
            atlas = new UnitSpriteAtlas();
            for (int i = 0; i < 4; i++)
            {
                var go = new GameObject("Defender " + (i + 1));
                var sprite = go.AddComponent<SpriteRenderer>();
                sprite.sprite = atlas.Get("rifle_squad");
                go.transform.position = new Vector3(-60 + i * 40, .1f, -155);
                go.transform.rotation = Quaternion.Euler(90, 0, 0);
                go.transform.localScale = Vector3.one * 1.5f;
            }
        }

        void SetCount(int count)
        {
            foreach (var a in attackers) Destroy(a.Root.gameObject);
            attackers.Clear();
            var random = new System.Random(138);
            for (int i = 0; i < count; i++)
            {
                var go = new GameObject("Attacker " + i);
                go.transform.position = new Vector3((float)random.NextDouble() * 170 - 85, 0, (float)random.NextDouble() * 280 - 80);
                go.transform.localScale = Vector3.one * .12f;
                foreach (var mesh in templates[i % templates.Length])
                {
                    var piece = new GameObject("Piece");
                    piece.transform.SetParent(go.transform, false);
                    piece.AddComponent<MeshFilter>().sharedMesh = mesh;
                    piece.AddComponent<MeshRenderer>().sharedMaterial = voxelMaterial;
                }
                attackers.Add(new Attacker { Root = go.transform, Speed = 5 + (float)random.NextDouble() * 3, Phase = (float)random.NextDouble() * 6.28f });
            }
        }

        void Update()
        {
            foreach (var a in attackers)
            {
                var p = a.Root.position;
                p.z -= a.Speed * Time.deltaTime;
                p.y = Mathf.Abs(Mathf.Sin(Time.time * 7f + a.Phase)) * .2f;
                if (p.z < -145) p.z = 195;
                a.Root.position = p;
            }
        }
    }
}
