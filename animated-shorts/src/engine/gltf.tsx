// Studio v5.0 — Remotion-Safe Auto-Floor & Auto-Scale GLB Loader (<GltfProp />)
// Fixes the React/R3F commit race condition by continuing render on the frame AFTER the primitive mounts
// in the Three.js scene, AND automatically grounds models to y=0 + normalizes height via `fitHeight`!

import React, { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { continueRender, delayRender, staticFile } from "remotion";
import type { V3 } from "./Stage";

type CachedEntry = { group: THREE.Group; size: THREE.Vector3; minY: number; centerXZ: [number, number] };
const cache = new Map<string, CachedEntry>();

function prepareClone(entry: CachedEntry, fitHeight?: number, ground = true, castShadow = true, receiveShadow = true) {
  const clone = entry.group.clone(true);
  clone.traverse((obj) => {
    const m = obj as THREE.Mesh;
    if (m.isMesh) {
      m.castShadow = castShadow;
      m.receiveShadow = receiveShadow;
      // Ensure cartoon-friendly roughness on imported meshes so Stage ink & lights look cohesive
      if (m.material) {
        const mats = Array.isArray(m.material) ? m.material : [m.material];
        for (const mat of mats) {
          const std = mat as THREE.MeshStandardMaterial;
          if (typeof std.roughness === "number") std.roughness = Math.max(0.55, std.roughness);
        }
      }
    }
  });
  const s = fitHeight && entry.size.y > 1e-4 ? fitHeight / entry.size.y : 1;
  const wrapper = new THREE.Group();
  clone.scale.setScalar(s);
  clone.position.set(
    -entry.centerXZ[0] * s,
    ground ? -entry.minY * s : 0,
    -entry.centerXZ[1] * s
  );
  wrapper.add(clone);
  return wrapper;
}

export const GltfProp: React.FC<{
  src: string; // e.g. "models/kenney/desk.glb", "models/kaykit/armchair.glb", "models/glb/Television_01.glb"
  pos?: V3;
  rot?: V3;
  scale?: number | V3;
  fitHeight?: number; // auto-scale model to exact world height in meters (e.g. 0.85 for a desk, 1.8 for a fridge!)
  ground?: boolean; // auto-snap bottom of bounding box onto pos.y (default true!)
  castShadow?: boolean;
  receiveShadow?: boolean;
}> = ({
  src,
  pos = [0, 0, 0],
  rot = [0, 0, 0],
  scale = 1,
  fitHeight,
  ground = true,
  castShadow = true,
  receiveShadow = true,
}) => {
  const { invalidate, advance } = useThree();
  const handleRef = useRef<number | null>(null);
  const [model, setModel] = useState<THREE.Group | null>(() => {
    const hit = cache.get(src);
    return hit ? prepareClone(hit, fitHeight, ground, castShadow, receiveShadow) : null;
  });

  // Step 1: Load GLB if not cached, holding Remotion render open until React mounts `model`
  useEffect(() => {
    if (model) return;
    const h = delayRender(`Loading GLB: ${src}`);
    handleRef.current = h;
    const loader = new GLTFLoader();
    loader.load(
      staticFile(src),
      (gltf) => {
        gltf.scene.updateMatrixWorld(true);
        const box = new THREE.Box3().setFromObject(gltf.scene);
        const size = new THREE.Vector3();
        const center = new THREE.Vector3();
        box.getSize(size);
        box.getCenter(center);
        const entry: CachedEntry = {
          group: gltf.scene,
          size,
          minY: isFinite(box.min.y) ? box.min.y : 0,
          centerXZ: [isFinite(center.x) ? center.x : 0, isFinite(center.z) ? center.z : 0],
        };
        cache.set(src, entry);
        setModel(prepareClone(entry, fitHeight, ground, castShadow, receiveShadow));
      },
      undefined,
      (err) => {
        console.warn(`[GltfProp] Failed to load ${src}:`, err);
        if (handleRef.current !== null) {
          continueRender(handleRef.current);
          handleRef.current = null;
        }
      }
    );
  }, [src, model, fitHeight, ground, castShadow, receiveShadow]);

  // Step 2: Force R3F `advance()` so Stage's custom WebGL Pipeline re-renders WITH the mounted GLB before releasing Remotion!
  useEffect(() => {
    if (!model || handleRef.current === null) return;
    invalidate();
    const id = requestAnimationFrame(() => {
      advance(performance.now());
      requestAnimationFrame(() => {
        advance(performance.now());
        if (handleRef.current !== null) {
          continueRender(handleRef.current);
          handleRef.current = null;
        }
      });
    });
    return () => cancelAnimationFrame(id);
  }, [model, invalidate, advance]);

  if (!model) return null;
  const sc: V3 = typeof scale === "number" ? [scale, scale, scale] : scale;
  return <primitive object={model} position={pos} rotation={rot} scale={sc} />;
};
