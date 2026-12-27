import hashlib
import unittest

from merkle import MerkleProof, MerkleTree, ProofStep, hash_leaf, hash_nodes


class MerkleTreeTests(unittest.TestCase):
    def test_empty_tree(self) -> None:
        tree = MerkleTree()
        self.assertEqual(len(tree), 0)
        self.assertEqual(tree.root_hash, hashlib.sha256(b"").digest())
        self.assertEqual(tree.root_hex, tree.root_hash.hex())
        self.assertEqual(tree.leaf_hashes, ())
        with self.assertRaises(IndexError):
            tree.proof(0)

    def test_single_leaf_tree(self) -> None:
        tree = MerkleTree([b"only-leaf"])
        self.assertEqual(len(tree), 1)
        self.assertEqual(tree.root_hash, hash_leaf(b"only-leaf"))
        proof = tree.proof(0)
        self.assertEqual(proof.steps, ())
        self.assertTrue(MerkleTree.verify_proof(b"only-leaf", proof))
        self.assertFalse(MerkleTree.verify_proof(b"other-leaf", proof))

    def test_power_of_two_and_odd_leaf_counts(self) -> None:
        for count in (2, 3, 4, 5, 7, 8):
            items = [f"item-{i}".encode("utf-8") for i in range(count)]
            tree = MerkleTree(items)
            self.assertEqual(len(tree), count)
            self.assertEqual(len(tree.leaf_hashes), count)

            for i, item in enumerate(items):
                proof = tree.proof(i)
                self.assertEqual(proof.leaf_index, i)
                self.assertTrue(MerkleTree.verify_proof(item, proof))
                self.assertFalse(MerkleTree.verify_proof(item + b"!", proof))

    def test_negative_indexing_and_bounds(self) -> None:
        tree = MerkleTree([b"a", b"b", b"c"])
        last_proof = tree.proof(-1)
        self.assertEqual(last_proof.leaf_index, 2)
        self.assertTrue(MerkleTree.verify_proof(b"c", last_proof))

        with self.assertRaises(IndexError):
            tree.proof(3)
        with self.assertRaises(IndexError):
            tree.proof(-4)

    def test_domain_separation_and_no_trailing_duplication(self) -> None:
        left = hash_leaf(b"left")
        right = hash_leaf(b"right")
        internal = hash_nodes(left, right)
        self.assertNotEqual(internal, hash_leaf(left + right))

        odd_tree = MerkleTree([b"a", b"b", b"c"])
        padded_tree = MerkleTree([b"a", b"b", b"c", b"c"])
        self.assertNotEqual(odd_tree.root_hash, padded_tree.root_hash)

    def test_tampered_proof_fails_verification(self) -> None:
        tree = MerkleTree([b"tx1", b"tx2", b"tx3", b"tx4"])
        proof = tree.proof(1)

        flipped_step = ProofStep(
            sibling_hash=proof.steps[0].sibling_hash,
            is_left=not proof.steps[0].is_left,
        )
        bad_direction = MerkleProof(
            leaf_index=proof.leaf_index,
            leaf_hash=proof.leaf_hash,
            root_hash=proof.root_hash,
            steps=(flipped_step,) + proof.steps[1:],
        )
        self.assertFalse(MerkleTree.verify_proof(b"tx2", bad_direction))

        wrong_root = MerkleProof(
            leaf_index=proof.leaf_index,
            leaf_hash=proof.leaf_hash,
            root_hash=b"\x00" * 32,
            steps=proof.steps,
        )
        self.assertFalse(MerkleTree.verify_proof(b"tx2", wrong_root))

    def test_bytearray_and_type_validation(self) -> None:
        tree = MerkleTree([bytearray(b"alpha"), b"beta"])
        self.assertTrue(MerkleTree.verify_proof(bytearray(b"alpha"), tree.proof(0)))

        with self.assertRaises(TypeError):
            MerkleTree(["not-bytes"])  # type: ignore[list-item]
        with self.assertRaises(TypeError):
            hash_leaf("not-bytes")  # type: ignore[arg-type]

    def test_proof_serialization_round_trip(self) -> None:
        tree = MerkleTree([b"a", b"b", b"c", b"d", b"e"])
        proof = tree.proof(2)
        payload = proof.to_dict()
        restored = MerkleProof.from_dict(payload)
        self.assertEqual(restored, proof)
        self.assertTrue(MerkleTree.verify_proof(b"c", restored))

    def test_proof_from_dict_validation(self) -> None:
        tree = MerkleTree([b"a", b"b"])
        valid = tree.proof(0).to_dict()

        bad_cases = [
            {**valid, "leaf_index": -1},
            {**valid, "leaf_index": True},
            {**valid, "leaf_hash": "not-hex"},
            {**valid, "root_hash": "aa" * 16},
            {**valid, "steps": "not-a-list"},
            {**valid, "steps": [{"sibling_hash": "bb" * 32, "is_left": "yes"}]},
        ]
        for case in bad_cases:
            with self.assertRaises(ValueError):
                MerkleProof.from_dict(case)


if __name__ == "__main__":
    unittest.main()
