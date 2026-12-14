using UnityEngine;

namespace Treeline.Render
{
    public sealed class DeathPreview : MonoBehaviour
    {
        BattlefieldUnitLayer layer;
        bool slow;
        bool captured;
        float started;
        static readonly string[] Names = { "Rifle", "Machine gun", "Sniper", "Explosive" };

        void Start()
        {
            layer = gameObject.AddComponent<BattlefieldUnitLayer>();
            layer.StartDeathPreview();
            started = Time.unscaledTime;
        }

        void Update()
        {
            if (Application.isBatchMode && !captured && Time.unscaledTime - started >= 2f)
            {
                captured = true;
                for (int i = 0; i < 4; i++) layer.PreviewDeath(i);
            }
        }

        void OnGUI()
        {
            float w = Screen.width / 4f;
            for (int i = 0; i < 4; i++)
                if (GUI.Button(new Rect(i * w + 4f, Screen.height - 70f, w - 8f, 42f), Names[i])) layer.PreviewDeath(i);
            if (GUI.Button(new Rect(8f, 8f, 180f, 40f), slow ? "Slow motion: on" : "Slow motion: off"))
            {
                slow = !slow;
                Time.timeScale = slow ? 0.25f : 1f;
            }
        }

        void OnDestroy() { Time.timeScale = 1f; }
    }
}
