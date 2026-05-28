from flask import Flask, render_template
from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import io
import base64
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for
from itertools import combinations
from flask import Flask, render_template, request
import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules
from flask import Flask, request, render_template, redirect, url_for
import pandas as pd
import numpy as np
import os
from flask import Flask, render_template, request
import pandas as pd
import numpy as np
from graphviz import Digraph
import os
from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import os
from mlxtend.frequent_patterns import apriori, association_rules
from sklearn.tree import DecisionTreeClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import LabelEncoder
import os
os.environ["PATH"] += os.pathsep + r'C:\Program Files\Graphviz\bin'
app = Flask(__name__)


# Route cho trang chủ
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/hesotuongquan/index")
def hesotuongquan_index():
    return render_template("hesotuongquan/index.html")


@app.route("/xapxitrenduoi/index")
def xapxitrenduoi_index():
    return render_template("xapxitrenduoi/index.html")


# <hesotuopngquan>
@app.route("/action_hesotuongquan", methods=["POST"])
def action_hesotuongquan():
    if (
        "file" not in request.files
        or "col1" not in request.form
        or "col2" not in request.form
    ):
        return redirect(request.url)

    file = request.files["file"]
    col1 = request.form["col1"]
    col2 = request.form["col2"]

    if file.filename == "" or col1 == "" or col2 == "":
        return redirect(request.url)

    # Đọc file Excel vào pandas DataFrame
    df = pd.read_excel(file)

    # Kiểm tra xem 2 cột có tồn tại trong DataFrame không
    if col1 not in df.columns or col2 not in df.columns:
        return (
            f"Cột '{col1}' hoặc '{col2}' không tồn tại trong dữ liệu. Vui lòng thử lại."
        )

    # Lọc dữ liệu chỉ với 2 cột đã chọn
    df_filtered = df[[col1, col2]].apply(pd.to_numeric, errors="coerce").dropna()

    # Tính hệ số tương quan giữa 2 cột
    correlation_value = df_filtered.corr().iloc[0, 1]

    # Trả về kết quả dưới dạng hình ảnh hiển thị trên trang web
    return render_template("hesotuongquan/index.html", data=correlation_value)


# <héotuopngquan>
@app.route("/khaosatsuphuthuoc/index")
def khaosatsuphuthuoc_index():
    return render_template("khaosatsuphuthuoc/index.html")


#  <phụ thuocj thược tính>
# Xử lý file Excel tải lên và tính toán tập rút gọn
@app.route("/action_khaosatsuphuthuoc", methods=["POST"])
def action_khaosatsuphuthuoc():

    # Kiểm tra các trường cần thiết
    if (
        "file" not in request.files
        or "col1" not in request.form
        or "col2" not in request.form
        or "col_qd" not in request.form
    ):
        return redirect(request.url)

    file = request.files["file"]
    col1 = request.form["col1"]
    col2 = request.form["col2"]
    col_qd = request.form["col_qd"]

    # Đọc file Excel vào pandas DataFrame
    try:
        df = pd.read_excel(file)
    except Exception as e:
        return f"Lỗi khi đọc file: {e}"

    # Danh sách các cột cần thiết cho tính toán
    B = [col1, col2]
    C = col_qd

    # Danh sách để lưu LowerBX
    LowerBX = set()

    # Nhóm các đối tượng theo giá trị của thuộc tính B
    grouped = df.groupby(B)

    # Tính LowerBX
    for name, group in grouped:
        # Lấy tập hợp các giá trị của C trong nhóm
        unique_values_in_C = group[C].unique()

        if (
            len(unique_values_in_C) == 1
        ):  # Nếu tất cả các đối tượng trong nhóm có cùng giá trị của C
            LowerBX.update(group["ID"].values)

    # Tính mức độ phụ thuộc γ_B(C)
    gamma_B_C = len(LowerBX) / len(df)

    # Trả về kết quả hiển thị trên web
    return render_template("khaosatsuphuthuoc/index.html", data=gamma_B_C)


#  </phụ thuocj thược tính>
# Xử lý file Excel tải lên và tính toán tập thô
@app.route("/xapxitrenduoi", methods=["POST"])
def action_xapxitrenduoi():
    if "file" not in request.files or not all(
        k in request.form for k in ["col1", "col2", "col_qd", "value"]
    ):
        return redirect(request.url)

    file = request.files["file"]
    col1 = request.form["col1"]
    col2 = request.form["col2"]
    col_qd = request.form["col_qd"]
    value = request.form["value"]

    if file.filename == "":
        return redirect(request.url)

    # Đọc file Excel vào pandas DataFrame
    try:
        df = pd.read_excel(file)
    except Exception as e:
        return f"Lỗi khi đọc file Excel: {e}"

    if col1 not in df.columns or col2 not in df.columns or col_qd not in df.columns:
        return "Tên cột không hợp lệ, vui lòng kiểm tra lại."

    # Tập X (đối tượng có thuộc tính 'col_qd' giá trị là value)
    x_df = df[df[col_qd] == value]

    # Danh sách để lưu LowerBX và UpperBX
    LowerBX = set()
    UpperX = set()

    # Tập thuộc tính B = {col1, col2}
    B = [col1, col2]

    # Nhóm các đối tượng theo giá trị của thuộc tính B
    grouped = df.groupby(B)

    # Tính LowerBX và UpperBX
    for _, group in grouped:
        ids_in_group = set(group["ID"].values)
        ids_in_x = set(x_df["ID"].values)

        if ids_in_group.issubset(ids_in_x):
            LowerBX.update(ids_in_group)
        if ids_in_group.intersection(ids_in_x):
            UpperX.update(ids_in_group)

    accuracy = len(LowerBX) / len(UpperX) if UpperX else 0

    return render_template(
        "xapxitrenduoi/index.html",
        Lower_BX=sorted(LowerBX),
        Upper_X=sorted(UpperX),
        accuracy=accuracy,
    )


@app.route("/rutgontaptho/index")
def rutgontaptho_index():
    return render_template("rutgontaptho/index.html")


# Xử lý file Excel tải lên và tính toán tập rút gọn
@app.route("/action_rutgontaptho", methods=["POST"])
def action_rutgontaptho():
    if "file" not in request.files:
        return redirect(request.url)

    file = request.files["file"]
    try:
        df = pd.read_excel(file)
    except Exception as e:
        return f"Lỗi khi đọc file: {e}"

    # Kiểm tra nếu cột mục tiêu 'Tuyển_dụng' tồn tại
    target_col = df.columns[-1]
    if target_col not in df.columns:
        return f"Cột mục tiêu '{target_col}' không tồn tại trong dữ liệu."

    # Hàm kiểm tra hai hàng có phân biệt được không
    def are_indiscernible(row1, row2, attributes):
        return all(row1[attr] == row2[attr] for attr in attributes)

    # Hàm tìm tập rút gọn
    def find_reduct(df, target_col):
        attributes = list(df.columns)
        attributes.remove(target_col)

        for i in range(1, len(attributes) + 1):
            for subset in combinations(attributes, i):
                consistent = True
                for idx1 in range(len(df)):
                    for idx2 in range(idx1 + 1, len(df)):
                        if (
                            are_indiscernible(df.iloc[idx1], df.iloc[idx2], subset)
                            and df.iloc[idx1][target_col] != df.iloc[idx2][target_col]
                        ):
                            consistent = False
                            break
                    if not consistent:
                        break
                if consistent:
                    return subset
        return None

    # Tìm tập rút gọn
    reduct = find_reduct(df, target_col)

    # Nếu không tìm thấy tập rút gọn
    if not reduct:
        reduct = "Không tìm thấy tập rút gọn phù hợp."

    # Trả về kết quả hiển thị trên web
    return render_template("rutgontaptho/index.html", data=reduct)


# Hàm tính tập phổ biến và luật kết hợp
def apriori_analysis(binary_data, min_support, min_confidence):
    # Tìm tập phổ biến
    frequent_itemsets = apriori(binary_data, min_support=min_support, use_colnames=True)

    # Tìm tập phổ biến tối đại
    def get_maximal_itemsets(frequent_itemsets):
        itemsets = frequent_itemsets["itemsets"].tolist()
        maximal_itemsets = []
        for itemset in itemsets:
            if not any(
                set(itemset).issubset(other) for other in itemsets if itemset != other
            ):
                maximal_itemsets.append(itemset)
        return maximal_itemsets

    maximal_itemsets = get_maximal_itemsets(frequent_itemsets)

    # Sinh các luật kết hợp (Thêm lỗi bắt ngoại lệ nếu không tìm thấy luật)
    if len(frequent_itemsets) > 0:
        rules = association_rules(
            frequent_itemsets,
            metric="confidence",
            min_threshold=min_confidence,
            num_itemsets=len(frequent_itemsets),
        )
    else:
        rules = pd.DataFrame()

    return frequent_itemsets, maximal_itemsets, rules


@app.route("/tapphobienvaluatkethop/index")
def tapphobien_index():
    return render_template("tapphobienvaluatkethop/index.html")


# Route để xử lý file tải lên và hiển thị kết quả
@app.route("/action_tapphobien", methods=["GET", "POST"])
def action_tapphobien():
    frequent_itemsets_html = None
    maximal_itemsets_html = None
    rules_html = None

    if request.method == "POST":
        # Lấy tham số từ Form người dùng nhập
        min_sup = float(request.form.get("min_support", 0.4))
        min_conf = float(request.form.get("min_confidence", 0.7))

        file = request.files.get("file")
        if file:
            if file.filename.endswith(".csv"):
                binary_data = pd.read_csv(file)
            elif file.filename.endswith(".xlsx"):
                binary_data = pd.read_excel(file)
            else:
                return "Vui lòng tải lên file CSV hoặc Excel!"

            binary_data = binary_data.applymap(lambda x: 1 if x else 0)

            # Truyền tham số vào hàm
            frequent_itemsets, maximal_itemsets, rules = apriori_analysis(
                binary_data, min_sup, min_conf
            )

            frequent_itemsets_html = (
                frequent_itemsets.to_html(
                    classes="table table-bordered", header="true", index=False
                )
                if not frequent_itemsets.empty
                else "Không tìm thấy"
            )
            maximal_itemsets_html = (
                str(maximal_itemsets) if maximal_itemsets else "Không tìm thấy"
            )
            rules_html = (
                rules[["antecedents", "consequents", "support", "confidence"]].to_html(
                    classes="table table-bordered", header="true", index=False
                )
                if not rules.empty
                else "Không tìm thấy"
            )

    return render_template(
        "tapphobienvaluatkethop/index.html",
        frequent_itemsets_html=frequent_itemsets_html,
        maximal_itemsets_html=maximal_itemsets_html,
        rules_html=rules_html,
    )


# <kmean>

app.config["UPLOAD_FOLDER"] = "./uploads"


# Hàm K-means
def initialize_centroids(data, k):
    np.random.seed(42)
    indices = np.random.choice(data.shape[0], k, replace=False)
    return data[indices]


def compute_distances(data, centroids):
    distances = np.zeros((data.shape[0], centroids.shape[0]))
    for i, centroid in enumerate(centroids):
        distances[:, i] = np.linalg.norm(data - centroid, axis=1)
    return distances


def update_labels(distances):
    return np.argmin(distances, axis=1)


def update_centroids(data, labels, k):
    centroids = np.zeros((k, data.shape[1]))
    for i in range(k):
        cluster_points = data[labels == i]
        if len(cluster_points) > 0:
            centroids[i, :] = cluster_points.mean(axis=0)
    return centroids


def k_means(data, k, max_iters=100, tol=1e-4):
    centroids = initialize_centroids(data, k)
    for _ in range(max_iters):
        old_centroids = centroids
        distances = compute_distances(data, centroids)
        labels = update_labels(distances)
        centroids = update_centroids(data, labels, k)
        if np.linalg.norm(centroids - old_centroids) < tol:
            break
    return centroids, labels


# Routes
@app.route("/kmean/index")
def kmean_index():
    return render_template("kmean/index.html")


@app.route("/action_kmean", methods=["POST"])
def action_kmean():
    if "file" not in request.files or "k" not in request.form:
        return "Lỗi: Thiếu file hoặc số cụm k", 400

    file = request.files["file"]

    if file.filename == "":
        return "Lỗi: Không có file nào được chọn", 400

    # Bắt lỗi nếu người dùng nhập k không phải là số
    try:
        k = int(request.form["k"])
    except ValueError:
        return "Lỗi: Số cụm k phải là một số nguyên", 400

    # Lấy số vòng lặp tối đa từ form (mặc định là 100 nếu bỏ trống hoặc nhập sai)
    try:
        max_iters = int(request.form.get("max_iters", 100))
    except ValueError:
        max_iters = 100

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(filepath)

    # Đọc dữ liệu từ file Excel
    data = pd.read_excel(filepath)
    data_array = data.values

    # Chạy K-means và truyền thêm tham số max_iters
    centroids, labels = k_means(data_array, k, max_iters=max_iters)

    # Hiển thị kết quả
    result = {
        "centroids": centroids.tolist(),
        "labels": labels.tolist(),
        "data_with_labels": data.assign(Cluster=labels + 1).to_html(),
        "k_used": k,
        "max_iters_used": max_iters,
    }

    return render_template("kmean/result.html", result=result)


# </kmean>
# <1>

app.config["UPLOAD_FOLDER"] = "uploads"
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


# Hàm tính Entropy
def entropy(target_col):
    elements, counts = np.unique(target_col, return_counts=True)
    total = len(target_col)
    entropy = -np.sum([(count / total) * np.log2(count / total) for count in counts])
    return entropy


# Hàm tính Entropy có điều kiện
def conditional_entropy(data, split_attr, target_attr):
    values, counts = np.unique(data[split_attr], return_counts=True)
    weighted_entropy = 0
    for i, value in enumerate(values):
        subset = data[data[split_attr] == value][target_attr]
        weighted_entropy += (counts[i] / np.sum(counts)) * entropy(subset)
    return weighted_entropy


# Hàm tính Information Gain
def information_gain(data, split_attr, target_attr):
    total_entropy = entropy(data[target_attr])
    return total_entropy - conditional_entropy(data, split_attr, target_attr)


# Hàm ID3 - Xây dựng cây quyết định dựa trên Information Gain
def id3(data, original_data, features, target_attr, parent_class=None):
    unique_classes = np.unique(data[target_attr])

    if len(unique_classes) == 1:
        return unique_classes[0]
    elif len(features) == 0:
        return parent_class
    elif len(data) == 0:
        return np.unique(original_data[target_attr])[
            np.argmax(np.unique(original_data[target_attr], return_counts=True)[1])
        ]
    else:
        parent_class = np.unique(data[target_attr])[
            np.argmax(np.unique(data[target_attr], return_counts=True)[1])
        ]
        gains = [information_gain(data, feature, target_attr) for feature in features]
        best_feature_index = np.argmax(gains)
        best_feature = features[best_feature_index]
        tree = {best_feature: {}}
        remaining_features = [f for f in features if f != best_feature]
        for value in np.unique(data[best_feature]):
            subset = data[data[best_feature] == value]
            subtree = id3(
                subset, original_data, remaining_features, target_attr, parent_class
            )
            tree[best_feature][value] = subtree
        return tree


# Hàm chuyển cây thành Graphviz
def build_graphviz(tree, graph=None, parent=None, edge_label=""):
    if graph is None:
        graph = Digraph(format="png")
        graph.attr("node", shape="box")

    for key, value in tree.items():
        if isinstance(value, dict):  # Nhánh
            node_id = f"{key}_{hash(str(value))}"
            graph.node(node_id, key)
            if parent:
                graph.edge(parent, node_id, edge_label)
            build_graphviz(value, graph, parent=node_id)
        else:  # Lá
            leaf_id = f"leaf_{hash(value)}"
            graph.node(leaf_id, str(value), shape="ellipse")
            if parent:
                graph.edge(parent, leaf_id, edge_label)
    return graph


# gain
@app.route("/gain", methods=["GET", "POST"])
def action_gain():
    gain_scores = {}
    if request.method == "POST":
        # Xử lý upload file
        file = request.files["file"]
        if file and file.filename.endswith(".xlsx"):
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(file_path)

            # Đọc file và tạo cây quyết định
            df = pd.read_excel(file_path)
            target_attr = df.columns[-1]
            features = df.columns[:-1]
            decision_tree = id3(df, df, features, target_attr)

            # Tính Gain cho từng cột
            for feature in features:
                gain_scores[feature] = information_gain(df, feature, target_attr)

            # Vẽ cây và lưu hình ảnh
            graph = build_graphviz(decision_tree)
            graph.render("static/decision_tree", format="png", cleanup=True)

            return render_template(
                "gain/index.html",
                image_path="static/decision_tree.png",
                gain_scores=gain_scores,
            )
    return render_template("gain/index.html", image_path=None, gain_scores=gain_scores)


# </1>
# <2>

app.config["UPLOAD_FOLDER"] = "uploads"
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


# Hàm tính chỉ số Gini
def gini_index(target_col):
    elements, counts = np.unique(target_col, return_counts=True)
    gini = 1
    for count in counts:
        prob = count / len(target_col)
        gini -= prob**2
    return gini


# Hàm tính Gini có điều kiện
def conditional_gini(data, split_attr, target_attr):
    values, counts = np.unique(data[split_attr], return_counts=True)
    weighted_gini = 0
    for i, value in enumerate(values):
        subset = data[data[split_attr] == value][target_attr]
        weighted_gini += (counts[i] / np.sum(counts)) * gini_index(subset)
    return weighted_gini


# Hàm ID3 - Xây dựng cây quyết định dựa trên Gini
def id3(data, original_data, features, target_attr, parent_class=None):
    unique_classes = np.unique(data[target_attr])

    if len(unique_classes) == 1:
        return unique_classes[0]
    elif len(features) == 0:
        return parent_class
    elif len(data) == 0:
        return np.unique(original_data[target_attr])[
            np.argmax(np.unique(original_data[target_attr], return_counts=True)[1])
        ]
    else:
        parent_class = np.unique(data[target_attr])[
            np.argmax(np.unique(data[target_attr], return_counts=True)[1])
        ]
        gini_gains = [
            conditional_gini(data, feature, target_attr) for feature in features
        ]
        best_feature_index = np.argmin(gini_gains)
        best_feature = features[best_feature_index]
        tree = {best_feature: {}}
        remaining_features = [f for f in features if f != best_feature]
        for value in np.unique(data[best_feature]):
            subset = data[data[best_feature] == value]
            subtree = id3(
                subset, original_data, remaining_features, target_attr, parent_class
            )
            tree[best_feature][value] = subtree
        return tree


# Hàm chuyển cây thành Graphviz
def build_graphviz(tree, graph=None, parent=None, edge_label=""):
    if graph is None:
        graph = Digraph(format="png")
        graph.attr("node", shape="box")

    for key, value in tree.items():
        if isinstance(value, dict):  # Nhánh
            node_id = f"{key}_{hash(str(value))}"
            graph.node(node_id, key)
            if parent:
                graph.edge(parent, node_id, edge_label)
            build_graphviz(value, graph, parent=node_id)
        else:  # Lá
            leaf_id = f"leaf_{hash(value)}"
            graph.node(leaf_id, str(value), shape="ellipse")
            if parent:
                graph.edge(parent, leaf_id, edge_label)
    return graph


# gini


@app.route("/gini", methods=["GET", "POST"])
def action_gini():
    gini_scores = {}
    if request.method == "POST":
        # Xử lý upload file
        file = request.files["file"]
        if file and file.filename.endswith(".xlsx"):
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(file_path)

            # Đọc file và tạo cây quyết định
            df = pd.read_excel(file_path)
            target_attr = df.columns[-1]
            features = df.columns[:-1]
            decision_tree = id3(df, df, features, target_attr)

            # Tính chỉ số Gini cho từng cột
            for feature in features:
                gini_scores[feature] = conditional_gini(df, feature, target_attr)

            # Vẽ cây và lưu hình ảnh
            graph = build_graphviz(decision_tree)
            graph.render("static/decision_tree", format="png", cleanup=True)

            return render_template(
                "gini/index.html",
                image_path="static/decision_tree.png",
                gini_scores=gini_scores,
            )
    return render_template("gini/index.html", image_path=None, gini_scores=gini_scores)


# </2>
# <native>

# Thư mục lưu file tải lên
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# native
@app.route("/native", methods=["GET", "POST"])
def action_native():
    if request.method == "POST" and "fileInput" in request.files:
        test_size_percent = float(request.form.get("test_size", 20))
        file = request.files["fileInput"]
        
        if file and file.filename.endswith((".xls", ".xlsx")):
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(filepath)
            data = pd.read_excel(filepath)
            columns = data.columns.tolist()

            # Tự động tìm cột mục tiêu
            target_column = data.nunique().idxmin()

            # Tách Features và Target
            X = data.drop(columns=[target_column])
            y = data[target_column]

            # TỐI ƯU: Dùng One-Hot Encoding cho X (Tránh lỗi khoảng cách LabelEncoder)
            X_encoded = pd.get_dummies(X, drop_first=True)
            # Encode Target y bằng LabelEncoder
            y_encoded = LabelEncoder().fit_transform(y)

            X_train, X_test, y_train, y_test = train_test_split(
                X_encoded, y_encoded, test_size=(test_size_percent/100.0), random_state=42
            )

            # Mô hình
            nb_no_smooth = GaussianNB(var_smoothing=0.0).fit(X_train, y_train)
            nb_with_smooth = GaussianNB().fit(X_train, y_train)

            return render_template(
                "native/result.html",
                accuracy_nb_no_smoothing=accuracy_score(y_test, nb_no_smooth.predict(X_test)),
                accuracy_nb_with_smoothing=accuracy_score(y_test, nb_with_smooth.predict(X_test)),
                columns=columns,
                selected_target=target_column,
                current_test_size=test_size_percent
            )
    return render_template("native/native.html")


# </native>
@app.route("/gain/index")
def gain_index():
    return render_template("gain/index.html")


@app.route("/gini/index")
def gini1_index():
    return render_template("gini/index.html")


@app.route("/native/native")
def native_index():
    return render_template("native/native.html")


# ==========================================
# GIẢI THUẬT MẠNG KOHONEN (SOM)
# ==========================================


def kohonen_network(data, k, max_iters=100, initial_lr=0.1):
    n_samples, n_features = data.shape
    # Khởi tạo trọng số ngẫu nhiên (chọn ngẫu nhiên k điểm từ dữ liệu)
    np.random.seed(42)
    weights = data[np.random.choice(n_samples, k, replace=False)].astype(float)

    for iteration in range(max_iters):
        # Tốc độ học (learning rate) giảm dần theo thời gian
        lr = initial_lr * (1.0 - iteration / max_iters)

        for i in range(n_samples):
            x = data[i]
            # Tìm nơ-ron chiến thắng (Best Matching Unit - BMU)
            distances = np.linalg.norm(weights - x, axis=1)
            bmu_idx = np.argmin(distances)

            # Cập nhật trọng số của nơ-ron chiến thắng tiến gần về phía dữ liệu
            weights[bmu_idx] += lr * (x - weights[bmu_idx])

    # Gán nhãn cụm sau khi đã train xong
    labels = []
    for i in range(n_samples):
        distances = np.linalg.norm(weights - data[i], axis=1)
        labels.append(np.argmin(distances))

    return weights, np.array(labels)


@app.route("/kohonen/index")
def kohonen_index():
    return render_template("kohonen/index.html")


@app.route("/action_kohonen", methods=["POST"])
def action_kohonen():
    if "file" not in request.files or "k" not in request.form:
        return "Lỗi: Thiếu file hoặc số cụm k", 400

    file = request.files["file"]
    if file.filename == "":
        return "Lỗi: Không có file nào được chọn", 400

    try:
        k = int(request.form["k"])
        max_iters = int(request.form.get("max_iters", 100))
        lr = float(request.form.get("lr", 0.1))
    except ValueError:
        return "Lỗi: Tham số không hợp lệ. Vui lòng nhập số.", 400

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(filepath)

    # Đọc dữ liệu từ file Excel
    data = pd.read_excel(filepath)
    data_array = data.values

    # Chạy thuật toán Kohonen
    weights, labels = kohonen_network(data_array, k, max_iters=max_iters, initial_lr=lr)

    # Hiển thị kết quả
    result = {
        "weights": np.round(weights, 2).tolist(),
        "labels": labels.tolist(),
        "data_with_labels": data.assign(Cluster=labels + 1).to_html(
            classes="table table-bordered table-striped text-center", index=False
        ),
        "k_used": k,
        "max_iters_used": max_iters,
        "lr_used": lr,
    }

    return render_template("kohonen/result.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)
