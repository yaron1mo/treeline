using System.Collections;
using System.Collections.Generic;
using Treeline.Render.Voxel;
using UnityEngine;
using UnityEngine.InputSystem;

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
            public int Type;
            public VoxelUnit Unit;
            public readonly List<Transform> Pieces = new List<Transform>();
            public readonly List<Transform> Particles = new List<Transform>();
            public readonly List<Mesh> HitMeshes = new List<Mesh>();
            public float Fade = 1f;
            public bool Fading;
        }
        readonly List<Attacker> attackers = new List<Attacker>();
        const int RemnantCap = 20;
        readonly Queue<Attacker> remnants = new Queue<Attacker>();
        readonly Dictionary<Collider, Attacker> targets = new Dictionary<Collider, Attacker>();
        readonly uint[][] sourcePixels = new uint[3][];
        readonly int[] sourceWidths = new int[3], sourceHeights = new int[3];
        readonly List<Mesh> hitMeshes = new List<Mesh>();
        readonly Mesh[][] templates = new Mesh[3][];
        Material voxelMaterial;
        UnitSpriteAtlas atlas;
        Camera view;
        static readonly int[] CrowdSizes = { 50, 100, 200, 300 };
        readonly Rect[] touchButtons = new Rect[4];
        GUIStyle counterStyle, buttonStyle;
        float fpsTime, fps;
        int fpsFrames;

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
#if UNITY_EDITOR
            if (System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-voxelBench") >= 0) StartCoroutine(Benchmark());
            if (System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-voxelDemo") >= 0) StartCoroutine(DemoHits());
            if (System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-voxelAutoHits") >= 0)
                for (int i = 0; i < 5; i++) Hit(attackers[i]);
#endif
        }

#if UNITY_EDITOR
        IEnumerator DemoHits()
        {
            yield return new WaitForSecondsRealtime(1.5f);
            int hit = 0;
            foreach (var a in attackers)
            {
                if (Mathf.Abs(a.Root.position.x) > 60 || Mathf.Abs(a.Root.position.z) > 65) continue;
                Hit(a);
                if (++hit == 5) break;
                yield return new WaitForSecondsRealtime(.6f);
            }
        }

        RenderTexture benchmarkTarget;
        IEnumerator Benchmark()
        {
            benchmarkTarget = new RenderTexture(720, 1280, 24);
            view.targetTexture = benchmarkTarget;
            foreach (int count in new[] { 100, 300 })
            {
                SetCount(count);
                yield return new WaitForSecondsRealtime(3);
                int start = Time.frameCount;
                float startTime = Time.realtimeSinceStartup;
                yield return new WaitForSecondsRealtime(10);
                float elapsed = Time.realtimeSinceStartup - startTime;
                Debug.Log(string.Format("[VoxelBench] attackers={0} frames={1} seconds={2:F2} fps={3:F2} resolution={4}x{5} gpu={6}", count, Time.frameCount - start, elapsed, (Time.frameCount - start) / elapsed, benchmarkTarget.width, benchmarkTarget.height, SystemInfo.graphicsDeviceName));
            }
            Debug.Log("[VoxelBench] complete");
        }

        void LateUpdate()
        {
            if (benchmarkTarget != null) view.Render();
        }
#endif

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
                sourcePixels[i] = pixels;
                sourceWidths[i] = tex.width;
                sourceHeights[i] = tex.height;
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
            foreach (var a in attackers) if (a.Root != null) Destroy(a.Root.gameObject);
            foreach (var mesh in hitMeshes) Destroy(mesh);
            hitMeshes.Clear();
            targets.Clear();
            remnants.Clear();
            attackers.Clear();
            var random = new System.Random(138);
            for (int i = 0; i < count; i++)
            {
                var go = new GameObject("Attacker " + i);
                go.transform.position = new Vector3((float)random.NextDouble() * 170 - 85, 0, (float)random.NextDouble() * 280 - 80);
                go.transform.localScale = Vector3.one * .12f;
                go.transform.rotation = Quaternion.Euler(0, 180, 0);
                int type = i % templates.Length;
                var attacker = new Attacker { Root = go.transform, Type = type, Speed = 5 + (float)random.NextDouble() * 3, Phase = (float)random.NextDouble() * 6.28f };
                foreach (var mesh in templates[type])
                {
                    var piece = new GameObject("Piece");
                    piece.transform.SetParent(go.transform, false);
                    piece.AddComponent<MeshFilter>().sharedMesh = mesh;
                    piece.AddComponent<MeshRenderer>().sharedMaterial = voxelMaterial;
                    attacker.Pieces.Add(piece.transform);
                }
                var collider = go.AddComponent<BoxCollider>();
                collider.center = new Vector3(0, 25, 0);
                collider.size = new Vector3(55, 55, 35);
                targets.Add(collider, attacker);
                attackers.Add(attacker);
            }
        }

        float GuiScale => Mathf.Max(.65f, Screen.width / 720f);
        Rect PanelRect(float scale)
        {
            Rect safe = Screen.safeArea;
            return new Rect(safe.x / scale + 8, (Screen.height - safe.yMax) / scale + 8,
                safe.width / scale - 16, 100);
        }

        void OnGUI()
        {
            float scale = GuiScale;
            Rect panel = PanelRect(scale);
            GUI.matrix = Matrix4x4.Scale(new Vector3(scale, scale, 1));
            if (counterStyle == null)
            {
                counterStyle = new GUIStyle(GUI.skin.label) { fontSize = 20 };
                buttonStyle = new GUIStyle(GUI.skin.button) { fontSize = 23 };
            }
            GUILayout.BeginArea(panel, GUI.skin.box);
            int alive = 0, pieces = 0, particles = 0;
            foreach (var a in attackers)
            {
                if (a.Root == null) continue;
                if (a.Unit == null) alive++;
                pieces += a.Pieces.Count;
                particles += a.Particles.Count;
            }
            GUILayout.Label(string.Format("FPS {0:0}   ATTACKERS {1}   PIECES {2}   PARTICLES {3}", fps, alive, pieces, particles), counterStyle);
            GUILayout.BeginHorizontal();
            for (int i = 0; i < CrowdSizes.Length; i++)
            {
                if (GUILayout.Button(CrowdSizes[i].ToString(), buttonStyle, GUILayout.Height(42))) SetCount(CrowdSizes[i]);
                if (Event.current.type == EventType.Repaint)
                {
                    var rect = GUILayoutUtility.GetLastRect();
                    rect.position += panel.position;
                    touchButtons[i] = rect;
                }
            }
            GUILayout.EndHorizontal();
            GUILayout.EndArea();
            var e = Event.current;
            bool touching = Touchscreen.current != null && Touchscreen.current.primaryTouch.press.isPressed;
            if (!touching && e.type == EventType.MouseDown && e.button == 0 && !panel.Contains(e.mousePosition))
            {
                TryHit(new Vector2(e.mousePosition.x * scale, Screen.height - e.mousePosition.y * scale));
                e.Use();
            }
            GUI.matrix = Matrix4x4.identity;
        }

        void TryHit(Vector2 screen)
        {
            if (view == null) return;
            foreach (var hit in Physics.RaycastAll(view.ScreenPointToRay(screen)))
            {
                if (!targets.TryGetValue(hit.collider, out var attacker)) continue;
                Hit(attacker);
                break;
            }
        }

        void HandleTouch()
        {
            var touch = Touchscreen.current;
            if (touch == null || !touch.primaryTouch.press.wasPressedThisFrame) return;
            Vector2 screen = touch.primaryTouch.position.ReadValue();
            float scale = GuiScale;
            Vector2 gui = new Vector2(screen.x / scale, (Screen.height - screen.y) / scale);
            if (PanelRect(scale).Contains(gui))
            {
                for (int i = 0; i < touchButtons.Length; i++)
                    if (touchButtons[i].Contains(gui)) { SetCount(CrowdSizes[i]); break; }
                return;
            }
            TryHit(screen);
        }

        void Hit(Attacker a)
        {
            int type = a.Type;
            var collider = a.Root.GetComponent<Collider>();
            targets.Remove(collider);
            collider.enabled = false;
            var position = a.Root.position;
            position.y = 0;
            a.Root.position = position;
            a.Unit = new VoxelUnit(sourcePixels[type], sourceWidths[type], sourceHeights[type], Random.Range(1, int.MaxValue));
            a.Unit.Hit((HitKind)Random.Range(0, 5), Random.value < .5f ? -1 : 1);
            var data = a.Unit.CopyPieces();
            for (int i = 0; i < data.Length; i++)
            {
                if (i >= a.Pieces.Count)
                {
                    var piece = new GameObject("Debris");
                    piece.transform.SetParent(a.Root, false);
                    piece.AddComponent<MeshFilter>();
                    piece.AddComponent<MeshRenderer>().sharedMaterial = voxelMaterial;
                    a.Pieces.Add(piece.transform);
                }
                var mesh = VoxelMesh.Build(data[i]);
                hitMeshes.Add(mesh);
                a.HitMeshes.Add(mesh);
                a.Pieces[i].GetComponent<MeshFilter>().sharedMesh = mesh;
            }
            for (int i = 0; i < a.Unit.ParticleCount; i++)
            {
                var particle = GameObject.CreatePrimitive(PrimitiveType.Cube);
                particle.name = "Goo";
                particle.transform.SetParent(a.Root, false);
                particle.transform.localScale = Vector3.one * 1.2f;
                Destroy(particle.GetComponent<Collider>());
                var renderer = particle.GetComponent<MeshRenderer>();
                renderer.sharedMaterial = voxelMaterial;
                uint c = a.Unit.GetParticle(i).Color;
                var block = new MaterialPropertyBlock();
                block.SetColor("_Color", new Color32((byte)c, (byte)(c >> 8), (byte)(c >> 16), 255));
                renderer.SetPropertyBlock(block);
                a.Particles.Add(particle.transform);
            }
            remnants.Enqueue(a);
            if (remnants.Count > RemnantCap) remnants.Dequeue().Fading = true;
            SyncRemnant(a);
        }

        void SyncRemnant(Attacker a)
        {
            for (int i = 0; i < a.Pieces.Count; i++)
            {
                var p = a.Unit.GetPiecePose(i);
                var m = Matrix4x4.identity;
                m.m00 = p.R00; m.m01 = p.R01; m.m02 = p.R02;
                m.m10 = p.R10; m.m11 = p.R11; m.m12 = p.R12;
                m.m20 = p.R20; m.m21 = p.R21; m.m22 = p.R22;
                a.Pieces[i].localPosition = new Vector3(p.X, p.Y, p.Z);
                a.Pieces[i].localRotation = m.rotation;
            }
            for (int i = 0; i < a.Particles.Count; i++)
            {
                var p = a.Unit.GetParticle(i);
                a.Particles[i].localPosition = new Vector3(p.X, p.Y, p.Z);
            }
        }

        void SetFade(Attacker a)
        {
            var block = new MaterialPropertyBlock();
            foreach (var t in a.Pieces)
            {
                var renderer = t.GetComponent<MeshRenderer>();
                renderer.GetPropertyBlock(block); block.SetFloat("_Fade", a.Fade); renderer.SetPropertyBlock(block);
            }
            foreach (var t in a.Particles)
            {
                var renderer = t.GetComponent<MeshRenderer>();
                renderer.GetPropertyBlock(block); block.SetFloat("_Fade", a.Fade); renderer.SetPropertyBlock(block);
            }
        }

        void Update()
        {
            HandleTouch();
            fpsFrames++;
            fpsTime += Time.unscaledDeltaTime;
            if (fpsTime >= .5f) { fps = fpsFrames / fpsTime; fpsFrames = 0; fpsTime = 0; }
            foreach (var a in attackers)
            {
                if (a.Root == null) continue;
                if (a.Unit != null)
                {
                    a.Unit.Step(Mathf.Min(Time.deltaTime, .05f));
                    SyncRemnant(a);
                    if (a.Fading)
                    {
                        a.Fade -= Time.deltaTime;
                        SetFade(a);
                        if (a.Fade <= 0)
                        {
                            foreach (var mesh in a.HitMeshes) { hitMeshes.Remove(mesh); Destroy(mesh); }
                            a.HitMeshes.Clear();
                            Destroy(a.Root.gameObject);
                        }
                    }
                    continue;
                }
                var p = a.Root.position;
                p.z -= a.Speed * Time.deltaTime;
                p.y = Mathf.Abs(Mathf.Sin(Time.time * 7f + a.Phase)) * .2f;
                if (p.z < -145) p.z = 195;
                a.Root.position = p;
            }
        }
    }
}
