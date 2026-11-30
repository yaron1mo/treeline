using System.Collections.Generic;
using UnityEngine;

namespace Treeline.Render
{
    // Visual-only parts. Reuse the same renderers after the part limit is reached.
    internal sealed class DebrisLayer
    {
        sealed class Piece
        {
            public GameObject Root;
            public SpriteRenderer Image, Shadow;
            public Vector2 Ground, Velocity;
            public float Height, Up, Spin, Angle;
            public int Bounces;
            public DebrisSettings.Part Rules;
            public bool Resting;
            public long Sequence;
        }
        readonly List<Piece> pieces = new List<Piece>();
        readonly Transform parent;
        readonly DebrisSettings settings;
        readonly Sprite shadowSprite;
        readonly Texture2D shadowTexture;
        int next;
        long sequence;

        internal DebrisLayer(Transform parent, DebrisSettings settings)
        {
            this.parent = parent; this.settings = settings;
            shadowTexture = new Texture2D(8, 8, TextureFormat.RGBA32, false);
            var pixels = new Color32[64];
            for (int y = 0; y < 8; y++) for (int x = 0; x < 8; x++)
                if ((x - 3.5f) * (x - 3.5f) + (y - 3.5f) * (y - 3.5f) < 14f)
                    pixels[y * 8 + x] = new Color32(20, 24, 18, 110);
            shadowTexture.filterMode = FilterMode.Point; shadowTexture.SetPixels32(pixels); shadowTexture.Apply();
            shadowSprite = Sprite.Create(shadowTexture, new Rect(0, 0, 8, 8), new Vector2(.5f, .5f), 4f);
        }

        internal void Throw(Sprite sprite, string kind, Vector2 ground, Vector2 direction, float strength, float scale)
        {
            if (sprite == null || !settings.Parts.TryGetValue(kind, out var rules)) return;
            Piece p;
            if (pieces.Count < settings.MaxParts)
            {
                p = new Piece { Root = new GameObject("Debris") };
                p.Root.transform.SetParent(parent, false);
                var shadow = new GameObject("Shadow"); shadow.transform.SetParent(p.Root.transform, false);
                p.Shadow = shadow.AddComponent<SpriteRenderer>(); p.Shadow.sprite = shadowSprite; p.Shadow.sortingOrder = 17;
                var image = new GameObject("Part"); image.transform.SetParent(p.Root.transform, false);
                p.Image = image.AddComponent<SpriteRenderer>(); p.Image.sortingOrder = 20; pieces.Add(p);
            }
            else { p = pieces[next]; next = (next + 1) % pieces.Count; }
            if (direction.sqrMagnitude < .0001f) direction = Random.insideUnitCircle.normalized;
            direction = Quaternion.Euler(0, 0, Random.Range(-25f, 25f)) * direction.normalized;
            float speed = strength * rules.Mass * Random.Range(.8f, 1.2f);
            p.Ground = ground; p.Velocity = direction * speed; p.Height = .1f;
            p.Up = speed * rules.Up * Random.Range(.7f, 1.3f);
            p.Spin = Random.Range(-rules.Spin, rules.Spin); p.Angle = 0; p.Bounces = 0;
            p.Rules = rules; p.Resting = false; p.Image.sprite = sprite; p.Image.transform.localScale = Vector3.one * scale;
            p.Sequence = sequence++;
            p.Image.color = Color.white;
            p.Root.SetActive(true);
        }

        internal void Tick(float dt)
        {
            foreach (Piece p in pieces)
            {
                if (!p.Resting)
                {
                    p.Ground += p.Velocity * dt; p.Angle += p.Spin * dt;
                    p.Spin *= Mathf.Exp(-p.Rules.Drag * dt);
                    if (p.Height > 0 || p.Up > 0)
                    {
                        p.Height += p.Up * dt; p.Up -= settings.Gravity * dt;
                        if (p.Height <= 0)
                        {
                            p.Height = 0; p.Up = -p.Up * p.Rules.Bounce; p.Velocity *= p.Rules.Friction;
                            p.Spin *= .5f; p.Bounces++;
                            if (p.Bounces >= 2 || p.Velocity.magnitude < .5f) p.Up = 0;
                        }
                    }
                    else
                    {
                        p.Velocity = Vector2.MoveTowards(p.Velocity, Vector2.zero, settings.Gravity * (1f - p.Rules.Friction) * dt);
                        if (p.Velocity.sqrMagnitude < .0025f) { p.Velocity = Vector2.zero; p.Resting = true; }
                    }
                }
                if (pieces.Count == settings.MaxParts)
                {
                    float alpha = Mathf.Clamp01((settings.MaxParts - (sequence - p.Sequence)) / 10f);
                    p.Image.color = new Color(1f, 1f, 1f, alpha);
                    p.Shadow.color = new Color(1f, 1f, 1f, alpha);
                }
                else p.Shadow.color = Color.white;
                p.Root.transform.localPosition = new Vector3(p.Ground.x, p.Ground.y, 0);
                p.Image.transform.localPosition = Vector3.up * (p.Height * settings.ZScale);
                p.Image.transform.localRotation = Quaternion.Euler(0, 0, p.Angle);
                float shadowSize = 1f / (1f + p.Height * .2f);
                p.Shadow.transform.localScale = new Vector3(shadowSize, shadowSize * .45f, 1f);
            }
        }

        internal void Clear()
        {
            foreach (Piece p in pieces) Object.Destroy(p.Root);
            pieces.Clear(); next = 0; sequence = 0;
        }
        internal void Dispose() { Clear(); Object.Destroy(shadowSprite); Object.Destroy(shadowTexture); }
    }
}
