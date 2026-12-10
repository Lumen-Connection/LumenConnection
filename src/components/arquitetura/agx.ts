import * as THREE from 'three'

/**
 * AgX com o visual "Medium High Contrast" do Blender, o mesmo dos renders.
 * O AgX do three é o básico (mais claro e chapado). Aqui as matrizes são as
 * do three e a curva do meio é uma tabela medida no Blender 5.3: 65 pontos
 * no espaço log do AgX (de 2^-12.47 a 2^4.03). Erro médio < 0,6% em cinzas
 * e cores saturadas.
 */
const CURVE = [
  0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
  0.00277, 0.0052, 0.00789, 0.01069, 0.01385, 0.01726, 0.02098, 0.025,
  0.02953, 0.03444, 0.0397, 0.0457, 0.0522, 0.05923, 0.0672, 0.07598,
  0.08553, 0.09626, 0.10835, 0.12158, 0.13626, 0.15319, 0.17182, 0.1922,
  0.21614, 0.2425, 0.27137, 0.30439, 0.34088, 0.38021, 0.42324, 0.46832,
  0.51352, 0.55774, 0.59912, 0.63858, 0.67611, 0.70996, 0.74183, 0.77179,
  0.79888, 0.82392, 0.84741, 0.86888, 0.88845, 0.90682, 0.92388, 0.93927,
  0.95375, 0.96735, 0.97962, 0.99092, 1.0, 1.0, 1.0, 1.0,
  1.0,
]

let installed = false

/** Troca o CustomToneMapping do three por este AgX (uma vez por página). */
export function installBlenderAgX() {
  if (installed) return
  installed = true
  const n = CURVE.length
  const glsl = /* glsl */ `
const float BLENDER_AGX[ ${n} ] = float[ ${n} ]( ${CURVE.map((v) => v.toFixed(5)).join(', ')} );

float blenderAgxCurve( float x ) {
	float f = x * ${(n - 1).toFixed(1)};
	int i = int( min( floor( f ), ${(n - 2).toFixed(1)} ) );
	return mix( BLENDER_AGX[ i ], BLENDER_AGX[ i + 1 ], f - float( i ) );
}

vec3 CustomToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;
	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = AgXInsetMatrix * ( LINEAR_SRGB_TO_LINEAR_REC2020 * color );
	color = clamp( ( log2( max( color, 1e-10 ) ) - AgxMinEv ) / ( AgxMaxEv - AgxMinEv ), 0.0, 1.0 );
	color = vec3( blenderAgxCurve( color.r ), blenderAgxCurve( color.g ), blenderAgxCurve( color.b ) );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	return clamp( color, 0.0, 1.0 );
}
`
  const stub = 'vec3 CustomToneMapping( vec3 color ) { return color; }'
  const chunk = THREE.ShaderChunk.tonemapping_pars_fragment
  if (chunk.includes(stub)) THREE.ShaderChunk.tonemapping_pars_fragment = chunk.replace(stub, glsl)
}
